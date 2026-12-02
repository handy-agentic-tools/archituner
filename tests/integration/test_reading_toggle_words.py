# covers: archituner/presentation/**
import json
import os
import pathlib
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
  api:   ["src/api/{glob}"]
  core:  ["src/core/{glob}"]
  model: ["src/model/{glob}"]
  util:  ["src/util/{glob}"]
  web:   ["src/web/{glob}"]

dependencies:
  allow:
    - api -> core
    - core -> util
  forbid:
    - api -> model
    - api -> util
    - api -> web
    - core -> api
    - core -> model
    - core -> web
    - model -> api
    - model -> core
    - model -> util
    - model -> web
    - util -> api
    - util -> core
    - util -> model
    - util -> web
    - web -> api
    - web -> core
    - web -> model
    - web -> util
---

## Boundaries

- `core -> *`: a stage never reaches back to the thing that constructed it, and never draws.
- `model -> *`: a representation computes nothing and depends on nothing.
- `util -> *`: a helper is reached, it never reaches.
- `web -> *`: a page is reached, it never reaches.
- `api -> model`: a representation is not the invocation's to draw.
- `api -> util`: the invocation reaches no helper past the stage it holds.
- `api -> web`: the invocation draws no page.
""".format(glob=GLOB)

FILES = {
    "src/api/entry.py": "import src.core.base\n",
    "src/core/base.py": "import src.model.shape\nimport src.util.math\n",
    "src/model/shape.py": "import src.api.entry\n",
    "src/util/math.py": "VALUE = 1\n",
    "src/web/page.py": "VALUE = 2\n",
}

RETIRED = ("state reading", "change reading", "baseline")
TOGGLE = {"state": "now", "change": "what changed"}
STATES = ("convergence", "divergence", "absence", "silence")
MOVES = ("improved", "unchanged", "regressed", "not compared")
SINCE = " file(s) since the snapshot"
EDITED = "import src.model.shape\nimport src.web.page\n"

STEPS = ({"label": "coverage", "type": "click", "dataset": {"view": "coverage"}},
         {"label": "change", "type": "click",
          "dataset": {"reading": "change"}},
         {"label": "pair", "type": "click",
          "dataset": {"pair": "util->web"}})

HARNESS = """const fs = require("fs");
const page = fs.readFileSync(process.argv[2], "utf8");
const steps = JSON.parse(process.argv[3]);
const body = page.split("<script>")[1].split("</script>")[0];
const regions = {}, snap = {}, errors = [], listeners = {}, made = {};
console.error = (...a) => errors.push(a.join(" "));
process.on("uncaughtException", e => errors.push(String(e)));
function element(sel) {
  if (made[sel]) return made[sel];
  const el = { id: sel, className: "", dataset: {},
    toggleAttribute() {}, focus() {}, selectedOptions: [] };
  Object.defineProperty(el, "innerHTML", { get() { return el._h || ""; },
    set(v) { el._h = String(v); regions[el.id] = el._h; } });
  Object.defineProperty(el, "textContent", { get() { return el._t || ""; },
    set(v) { el._t = String(v); regions[el.id] = el._t; } });
  made[sel] = el;
  return el;
}
globalThis.document = {
  querySelector: element,
  addEventListener(type, fn) {
    (listeners[type] = listeners[type] || []).push(fn); },
};
globalThis.take = label => { snap[label] = {...regions}; };
globalThis.dispatch = () => {
  for (const step of steps) {
    try {
      if (step.type === "input") {
        for (const fn of listeners.input)
          fn({ target: { id: "search", value: step.value } });
      } else {
        const target = { dataset: step.dataset };
        target.closest = sel => {
          const names = String(sel).match(/data-[a-z-]+/g) || [];
          const hit = names.some(name => target.dataset[name.slice(5)
            .replace(/-([a-z])/g, (m, c) => c.toUpperCase())] !== undefined);
          return hit ? target : null;
        };
        for (const fn of listeners.click) fn({ target });
      }
    } catch (e) { errors.push(String(e)); }
    globalThis.take(step.label);
  }
};
require("vm").runInThisContext(body + "\\n;take('rest');dispatch();");
process.stdout.write(JSON.stringify({ snap, errors }));
"""

BUTTON = re.compile(r"data-reading='([^']*)'[^>]*>([^<]*)<")
UNSEEN = re.compile(r"<style.*?</style>|<script.*?</script>", re.S)
SAID = re.compile(r"(?:title|aria-label)='([^']*)'")
TAGS = re.compile(r"<[^>]*>")


def spoken(markup):
    body = UNSEEN.sub(" ", markup)
    return " ".join(SAID.findall(body) + [TAGS.sub(" ", body)]).lower()


def words(markup):
    return " ".join(TAGS.sub(" ", UNSEEN.sub(" ", markup)).split())


def spoken_all(markup, snap):
    every = [markup]
    for regions in snap.values():
        every += list(regions.values())
    return " ".join(spoken(one) for one in every)


def plant(tree, rel, text):
    path = os.path.join(tree, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pathlib.Path(path).write_text(text, encoding="utf-8")


def run(*args):
    proc = subprocess.run([sys.executable, "-m", "archituner", *args],
                          cwd=REPO, capture_output=True, text=True,
                          timeout=120)
    assert proc.returncode == 0, (proc.returncode, proc.stdout, proc.stderr)
    return proc


def drive(home, page, steps):
    harness = pathlib.Path(home, "harness.js")
    harness.write_text(HARNESS, encoding="utf-8")
    proc = subprocess.run(["node", str(harness), page, json.dumps(steps)],
                          cwd=home, capture_output=True, text=True,
                          timeout=120)
    proc.check_returncode()
    answer = json.loads(proc.stdout)
    assert answer["errors"] == [], answer["errors"]
    return answer["snap"]


def scenario(home, snapshot):
    tree = os.path.join(home, "tree")
    os.mkdir(tree)
    plant(tree, "ARCHITECTURE.md", CONTRACT)
    for rel, text in FILES.items():
        plant(tree, rel, text)
    contract = os.path.join(tree, "ARCHITECTURE.md")
    if snapshot:
        run(contract, "--baseline")
        plant(tree, "src/util/math.py", EDITED)
    page = os.path.join(home, "page.html")
    run(contract, "-o", page)
    markup = pathlib.Path(page).read_text(encoding="utf-8").split("<script>")[0]
    return markup, drive(home, page, STEPS)


PLAIN = scenario(tempfile.mkdtemp(), False)
CHANGED = scenario(tempfile.mkdtemp(), True)


def test_without_a_snapshot_the_page_has_no_reading_toggle_at_all():
    markup, snap = PLAIN
    found = BUTTON.findall(markup)
    for regions in snap.values():
        slot = regions.get("#reading", "")
        found += BUTTON.findall(slot) + words(slot).split()
    assert found == [], found


def test_without_a_snapshot_the_page_shows_none_of_the_retired_words():
    left = [word for word in RETIRED if word in spoken_all(*PLAIN)]
    assert not left, left


def test_without_a_snapshot_the_page_opens_on_now():
    assert PLAIN[1]["rest"]["#view"].strip()
    legend = words(PLAIN[1]["rest"]["#legend"])
    assert all(word in legend for word in STATES), legend
    assert not any(word in legend for word in MOVES), legend


def test_with_a_snapshot_the_toggle_reads_now_and_what_changed():
    found = BUTTON.findall(CHANGED[1]["change"]["#reading"])
    assert set(found) == set(TOGGLE.items()), found


def test_with_a_snapshot_the_toggle_holds_only_its_two_labels():
    for regions in CHANGED[1].values():
        assert words(regions["#reading"]) == "now what changed", \
            regions["#reading"]


def test_with_a_snapshot_the_change_speaks_of_the_snapshot_and_never_the_baseline():
    markup, snap = CHANGED
    view = spoken(snap["change"]["#view"])
    panel = spoken(snap["pair"]["#panel-body"])
    assert SINCE in view, view[-400:]
    assert "since the snapshot" in panel, panel[:400]
    blob = spoken_all(markup, snap)
    at = blob.find("baseline")
    assert at < 0, blob[max(at - 100, 0):at + 100]


if __name__ == "__main__":
    TESTS = (test_without_a_snapshot_the_page_has_no_reading_toggle_at_all,
             test_without_a_snapshot_the_page_shows_none_of_the_retired_words,
             test_without_a_snapshot_the_page_opens_on_now,
             test_with_a_snapshot_the_toggle_reads_now_and_what_changed,
             test_with_a_snapshot_the_toggle_holds_only_its_two_labels,
             test_with_a_snapshot_the_change_speaks_of_the_snapshot_and_never_the_baseline)
    for test in TESTS:
        test()
        print(f"PASS  {test.__name__}")
    print("all green")
