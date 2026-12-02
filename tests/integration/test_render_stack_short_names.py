# covers: archituner/presentation/**
import json
import os
import re
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

STAR = "*"
GLOB = STAR + STAR

CONTRACT = """---
layers:
  app: ["src/app/{glob}"]
  app.engine: ["src/engine/{glob}"]
  app.engine.ignition: ["src/ignition/{glob}"]
  app.engine.timing: ["src/timing/{glob}"]

dependencies:
  allow:
    - app.engine.ignition -> app.engine.timing
  forbid:
    - app.engine.timing -> app.engine.ignition
---

## Boundaries

- `app.engine.timing -> app.engine.ignition`: a stage never reaches back to
the thing that constructed it.
""".format(glob=GLOB)

FILES = {
    "src/app/main.py": "import src.engine.work\n",
    "src/engine/work.py": "import src.ignition.spark\n",
    "src/ignition/spark.py": "import src.timing.gear\n",
    "src/timing/gear.py": "VALUE = 1\n",
}

FULL = ("app", "app.engine", "app.engine.ignition", "app.engine.timing")

LAST = {"app": "app", "app.engine": "engine",
        "app.engine.ignition": "ignition", "app.engine.timing": "timing"}

MOVED_NESTED = "app.engine.ignition"
MOVED_MARK = "▼"
MOVED_LABEL = re.compile("data-layer='" + re.escape(MOVED_NESTED)
                         + "'[^>]*>.*?<text[^>]*>(.*?)</text>", re.S)

HARNESS = """const fs = require("fs");
const page = fs.readFileSync(process.argv[2], "utf8");
const pre = process.argv[3] || "";
const body = page.split("<script>")[1].split("</script>")[0];
const errors = [], made = {};
console.error = (...a) => errors.push(a.join(" "));
process.on("uncaughtException", e => errors.push(String(e)));
function element(sel) {
  if (made[sel]) return made[sel];
  const el = { id: sel, className: "", dataset: {},
    toggleAttribute() {}, focus() {}, selectedOptions: [] };
  Object.defineProperty(el, "innerHTML", { get() { return el._h || ""; },
    set(v) { el._h = String(v); } });
  Object.defineProperty(el, "textContent", { get() { return el._t || ""; },
    set(v) { el._t = String(v); } });
  made[sel] = el;
  return el;
}
globalThis.document = {
  querySelector: element,
  addEventListener() {},
};
globalThis.drawBoth = () => ({ wide: drawLayers(), narrow: drawColumn() });
let stages = null, failed = null;
try {
  stages = JSON.parse(require("vm").runInThisContext(
    body + "\\n;" + pre + ";JSON.stringify(drawBoth())"));
} catch (e) { failed = String(e); }
process.stdout.write(JSON.stringify({ stages, failed, errors }));
"""

BOX = re.compile(r"<g class='node[^']*'([^>]*)>(.*?)</g>", re.S)


def plant(tree, rel, text):
    path = os.path.join(tree, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def node_of(home, page, pre):
    harness = os.path.join(home, "harness.js")
    with open(harness, "w", encoding="utf-8") as handle:
        handle.write(HARNESS)
    proc = subprocess.run(["node", harness, page, pre], cwd=home,
                          capture_output=True, text=True, timeout=120)
    assert proc.returncode == 0, (proc.returncode, proc.stdout, proc.stderr)
    out = json.loads(proc.stdout)
    assert [out["failed"], out["errors"]] == [None, []], out
    return out["stages"]


def rendered_of(home, tree, pre):
    page = os.path.join(tree, "page.html")
    proc = subprocess.run([sys.executable, "-m", "archituner",
                           os.path.join(tree, "ARCHITECTURE.md"), "-o", page],
                          cwd=REPO, capture_output=True, text=True,
                          timeout=120)
    assert proc.returncode == 0, (proc.returncode, proc.stdout, proc.stderr)
    return node_of(home, page, pre)


def planted_of(home):
    tree = os.path.join(home, "tree")
    os.mkdir(tree)
    plant(tree, "ARCHITECTURE.md", CONTRACT)
    for rel, text in FILES.items():
        plant(tree, rel, text)
    return tree


def drawn_of(home):
    return rendered_of(home, planted_of(home), "")


def changed_drawn_of(home):
    tree = planted_of(home)
    contract = os.path.join(tree, "ARCHITECTURE.md")
    proc = subprocess.run([sys.executable, "-m", "archituner", contract,
                           "--baseline"], cwd=REPO, capture_output=True,
                          text=True, timeout=120)
    assert proc.returncode == 0, (proc.returncode, proc.stdout, proc.stderr)
    plant(tree, "src/ignition/spark.py", "VALUE = 1\n")
    return rendered_of(home, tree, "reading = 'change'")


def boxes_of(svg):
    found = []
    for head, body in BOX.findall(svg):
        layer = re.search(r"data-layer='([^']*)'", head)
        label = re.search(r"<text[^>]*>(.*?)</text>", body, re.S)
        found.append((layer.group(1) if layer else None,
                      label.group(1) if label else None,
                      re.findall(r"<title[^>]*>(.*?)</title>", body, re.S)))
    return found


def check_stage(svg, reading):
    boxes = boxes_of(svg)
    assert sorted(box[0] for box in boxes) == sorted(FULL), (
        reading + ": the stack's boxes are not one per declared layer with "
        "the full dotted name in data-layer, which only the label may "
        "shorten: ", sorted(FULL), sorted(box[0] for box in boxes))
    wrong = [(layer, label, LAST[layer], titles)
             for layer, label, titles in boxes
             if label != LAST[layer] or titles != [layer]]
    assert not wrong, (reading + ": a nested layer box's label is not "
        "exactly its last dotted segment, a top-level box's label is not "
        "its whole name, or a box does not carry exactly one title element "
        "holding its full dotted name - shown as (data-layer, label, "
        "wanted, titles): ", wrong)


def check_changed(svg, reading):
    wanted = MOVED_MARK + " " + LAST[MOVED_NESTED]
    found = MOVED_LABEL.findall(svg)
    assert found == [wanted], (reading + ": a moved nested layer box's "
        "label is not the change reading's move glyph, a space, then its "
        "last dotted segment - the prefix the change reading puts before "
        "the label stays where it was, before the name only the label "
        "shortens: ", wanted, found)


def test_the_wide_stack_keeps_the_move_prefix_before_a_moved_box_s_name():
    with tempfile.TemporaryDirectory() as home:
        stages = changed_drawn_of(home)
    check_changed(stages["wide"], "wide stack")


def test_the_narrow_column_keeps_the_move_prefix_before_a_moved_box_s_name():
    with tempfile.TemporaryDirectory() as home:
        stages = changed_drawn_of(home)
    check_changed(stages["narrow"], "narrow column")


def test_the_wide_stack_shows_a_nested_box_s_last_segment_under_a_title():
    with tempfile.TemporaryDirectory() as home:
        stages = drawn_of(home)
    check_stage(stages["wide"], "wide stack")


def test_the_narrow_column_shows_the_same_last_segments_and_titles():
    with tempfile.TemporaryDirectory() as home:
        stages = drawn_of(home)
    check_stage(stages["narrow"], "narrow column")


if __name__ == "__main__":
    failures = 0
    for name, test in sorted(globals().items()):
        if name.startswith("test_"):
            try:
                test()
                print(f"PASS  {name}")
            except Exception as e:
                print(f"FAIL  {name}  {type(e).__name__}: {e}")
                failures += 1
    print(f"{failures} failed" if failures else "all green")
    raise SystemExit(1 if failures else 0)
