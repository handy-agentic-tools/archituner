# covers: archituner/presentation/assets/*.js archituner/presentation/assets/*.css archituner/presentation/page/shell/shell.py
import json
import os
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
VIEWPORT = 1500
DEFAULT = 320
STEP = 16
CAP = VIEWPORT - 560
START = VIEWPORT - DEFAULT
ONCE = [{"op": "down", "x": START}, {"op": "move", "x": START - 80},
        {"op": "up", "x": START - 80}]
KEYS = [{"op": "focus"}, {"op": "key", "key": "ArrowLeft"},
        {"op": "key", "key": "ArrowLeft"}, {"op": "key", "key": "ArrowRight"},
        {"op": "key", "key": "ArrowRight"}, {"op": "key", "key": "ArrowRight"}]
KEYS += [{"op": "key", "key": "ArrowLeft"}] * 100
FILES = {"src/app/main.py": "import src.web.page\n",
         "src/web/page.py": "VALUE = 1\n"}
CONTRACT = (
    "---\n"
    "layers:\n"
    '  app: ["src/app/main.py"]\n'
    '  web: ["src/web/page.py"]\n'
    "\n"
    "dependencies:\n"
    "  allow:\n"
    "    - app -> web\n"
    "  forbid:\n"
    "    - web -> app\n"
    "---\n"
    "\n"
    "## Boundaries\n"
    "\n"
    "- `web -> app`: a stage never reaches back to its builder.\n"
)

HARNESS = r"""(() => {
const fs = require("fs");
const conf = JSON.parse(process.argv[3]);
const page = fs.readFileSync(process.argv[2], "utf8");
const body = page.split("<script>")[1].split("</script>")[0];
const errors = [], writes = [], registry = [], owners = [], made = {};
const stored = Object.assign({}, conf.store || {}), W = conf.innerWidth;
console.error = (...a) => errors.push(a.join(" "));
process.on("uncaughtException", e => errors.push(String(e)));
const unitsNow = () => {
  for (let i = writes.length - 1; i >= 0; i--) {
    const one = writes[i];
    if ((one.who === "detail" || one.who === "html")
        && ["width", "flex", "flex-basis", "--panel-w", "cssText", "style"]
            .includes(one.prop)) {
      const found = /var\(--u\)\s*\*\s*([0-9.]+)/.exec(one.value);
      if (found) return parseFloat(found[1]);
    }
  }
  return 320;
};
const compound = (part, who) => {
  if (!who) return false;
  part = part.replace(/:[a-z-]+(\([^)]*\))?/g, "").trim();
  if (!part) return true;
  const tag = /^([a-zA-Z][\w-]*)/.exec(part);
  if (tag && tag[1] !== who.tag) return false;
  const id = /#([\w-]+)/.exec(part);
  if (id && who.id !== id[1]) return false;
  for (const one of part.match(/\.([\w-]+)/g) || [])
    if (!who.classes.includes(one.slice(1))) return false;
  for (const one of part.match(/\[([^\]]+)\]/g) || []) {
    const m = /^\[([\w-]+)(?:='([^']*)')?\]$/.exec(one);
    if (!m || !(m[1] in who.attrs) || (m[2] !== undefined
        && String(who.attrs[m[1]]) !== m[2])) return false;
  }
  return true;
};
const matches = (sel, who) => sel.split(",").some(part => {
  const bits = part.trim().replace(/>/g, " ").split(/\s+/);
  return compound(bits[bits.length - 1], who);
});
const styleOf = who => {
  const own = {};
  const note = (prop, value) => {
    writes.push({who, prop: String(prop), value: String(value)});
    own[prop] = String(value);
  };
  return new Proxy(own, {
    get(target, prop) {
      if (prop === "setProperty") return (n, v) => note(n, v);
      if (prop === "cssText")
        return Object.keys(own).map(k => k + ": " + own[k]).join("; ");
      return own[prop] || "";
    },
    set(target, prop, value) { note(prop, value); return true; }
  });
};
const box = (x, w) => ({left: x, right: x + w, width: w});
const rectOf = who => {
  const u = unitsNow();
  return who === "sep" ? box(W - u, 0)
    : who === "detail" ? box(W - u, u)
    : who === "main" ? box(0, W - u) : box(0, W);
};
const make = (init = {}) => {
  const attrs = Object.assign({}, init.attrs || {});
  const one = {tag: init.tag || "div", attrs, id: attrs.id || "",
    classes: String(attrs.class || "").split(/\s+/).filter(Boolean),
    innerHTML: "", textContent: ""};
  const who = one.id || one.tag;
  one.style = styleOf(who);
  one.setAttribute = (n, v) => {
    one.attrs[n] = String(v);
    if (n === "id") one.id = String(v);
    if (n === "class") one.classes = String(v).split(/\s+/).filter(Boolean);
    if (n === "style") writes.push({who, prop: "style", value: String(v)});
  };
  one.toggleAttribute = (n, force) => {
    const on = force === undefined ? !(n in one.attrs) : !!force;
    if (on) one.attrs[n] = ""; else delete one.attrs[n];
    return on;
  };
  one.addEventListener = (t, f) => registry.push({owner: one, type: t, fn: f});
  one.focus = () => { document.activeElement = one; };
  one.getBoundingClientRect = () => rectOf(who);
  one.setPointerCapture = () => {};
  owners.push(one);
  return one;
};
const docOwner = {}, winOwner = {};
const drop = owner => (t, f) => {
  const at = registry.findIndex(r => r.owner === owner && r.type === t
    && r.fn === f);
  if (at >= 0) registry.splice(at, 1);
};
const document = {
  documentElement: make({tag: "html"}),
  activeElement: null,
  addEventListener: (t, f) => registry.push({owner: docOwner, type: t, fn: f}),
  removeEventListener: drop(docOwner),
  querySelector: sel => {
    if (made[sel]) return made[sel];
    if (sep && matches(sel, sep)) return sep;
    const bare = sel.trim();
    return made[sel] = make({attrs: /^#([\w-]+)$/.test(bare)
      ? {id: bare.slice(1)} : {}});
  },
  getElementById: id => {
    if (made["#" + id]) return made["#" + id];
    if (sep && sep.id === id) return sep;
    return made["#" + id] = make({attrs: {id}});
  },
};
globalThis.document = document;
const window = {innerWidth: W,
  addEventListener: (t, f) => registry.push({owner: winOwner, type: t, fn: f}),
  removeEventListener: drop(winOwner)};
globalThis.window = window;
globalThis.requestAnimationFrame = fn => { fn(); return 0; };
if (conf.storage !== "absent") {
  globalThis.localStorage = {
    getItem: k => {
      if (conf.storage === "read-throws")
        throw new Error("storage read refused");
      return k in stored ? stored[k] : null;
    },
    setItem: (k, v) => {
      if (conf.storage === "write-throws")
        throw new Error("storage write refused");
      stored[k] = String(v);
    },
    removeItem: k => { delete stored[k]; },
  };
}
const head = page.slice(0, page.indexOf("<script>")).replace(/"/g, "'");
const TAGS = /<([a-zA-Z][\w-]*)((?:\s[\w-]+='[^']*')*)/g,
  ATTS = /([\w-]+)='([^']*)'/g;
let scan, one, first = null, sepTag = "div";
while ((scan = TAGS.exec(head))) {
  const attrs = {};
  while ((one = ATTS.exec(scan[2]))) attrs[one[1].toLowerCase()] = one[2];
  if (attrs.role !== "separator") continue;
  if (!first) { first = attrs; sepTag = scan[1].toLowerCase(); }
}
const sep = first ? make({tag: sepTag, attrs: first}) : null;
const fire = (type, props, target) => {
  const ev = Object.assign({type, target, pointerId: 1,
    preventDefault: () => {}, stopPropagation: () => {}}, props);
  for (const owner of owners.concat([docOwner, winOwner]))
    for (const entry of registry.slice())
      if (entry.owner === owner && entry.type === type) {
        ev.currentTarget = owner === docOwner ? document
          : owner === winOwner ? window : owner;
        try { entry.fn.call(ev.currentTarget, ev); }
        catch (e) { errors.push(type + ": " + e); }
      }
};
const step = one => {
  if (one.op === "focus") { sep.focus(); return; }
  if (one.op === "key") { fire("keydown", {key: one.key}, sep); return; }
  fire((registry.some(r => r.type === "pointerdown") ? "pointer" : "mouse")
    + one.op, {clientX: one.x, buttons: one.op === "up" ? 0 : 1}, sep);
};
try { require("vm").runInThisContext(body); }
catch (e) { errors.push("open: " + e); }
const trace = [unitsNow()];
for (const one of conf.steps) {
  try { step(one); } catch (e) { errors.push(one.op + ": " + e); }
  trace.push(unitsNow());
}
process.stdout.write(JSON.stringify({errors, trace, stored}));
})();
"""


def render(home):
    tree = os.path.join(home, "tree")
    for name, text in dict(FILES, **{"ARCHITECTURE.md": CONTRACT}).items():
        path = os.path.join(tree, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as one:
            one.write(text)
    page = os.path.join(home, "page.html")
    done = subprocess.run([sys.executable, "-m", "archituner",
                           os.path.join(tree, "ARCHITECTURE.md"), "-o", page],
                          cwd=REPO, capture_output=True, text=True,
                          timeout=120)
    assert done.returncode == 0, done.stderr
    return page


def scenario(home, page_path, steps, storage="working", store=None):
    conf = json.dumps({"steps": steps, "storage": storage, "store": store
                       or {}, "innerWidth": VIEWPORT})
    done = subprocess.run(["node", "-", page_path, conf], input=HARNESS,
                          cwd=home, capture_output=True, text=True,
                          timeout=120)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_the_keyboard_moves_the_width_a_step_at_a_time_within_the_bounds():
    with tempfile.TemporaryDirectory() as home:
        done = scenario(home, render(home), KEYS)
    assert done["trace"][1:7] == [DEFAULT, DEFAULT + STEP,
                                  DEFAULT + 2 * STEP, DEFAULT + STEP,
                                  DEFAULT, DEFAULT], done["trace"]
    assert DEFAULT < done["trace"][-1] <= CAP, done["trace"]
    assert done["errors"] == [], done["errors"]
    assert any(str(done["trace"][-1]) in one
               for one in done["stored"].values()), done["stored"]


def test_the_width_chosen_survives_a_reopen_and_storage_that_fails():
    with tempfile.TemporaryDirectory() as home:
        page_path = render(home)
        once = scenario(home, page_path, ONCE)
        runs = {"rest": scenario(home, page_path, []),
                "again": scenario(home, page_path, [], store=once["stored"]),
                "absent": scenario(home, page_path, [], storage="absent"),
                "shut": scenario(home, page_path, [], storage="read-throws"),
                "deaf": scenario(home, page_path, ONCE,
                                 storage="write-throws")}
    seen = {name: one["trace"] for name, one in runs.items()}
    assert once["trace"] == [DEFAULT, DEFAULT, DEFAULT + 80, DEFAULT + 80], \
        once["trace"]
    assert once["errors"] == [], once["errors"]
    assert once["stored"], "the width chosen was not stored"
    assert seen == {"rest": [DEFAULT], "again": [DEFAULT + 80],
                    "absent": [DEFAULT], "shut": [DEFAULT],
                    "deaf": [DEFAULT, DEFAULT, DEFAULT + 80, DEFAULT + 80]}, \
        seen
    assert all(one["errors"] == [] for one in runs.values()), seen


if __name__ == "__main__":
    failed = 0
    for name, test in sorted(globals().items()):
        if name.startswith("test_"):
            try:
                test()
                print(f"PASS  {name}")
            except Exception as e:
                print(f"FAIL  {name}  {type(e).__name__}: {e}")
                failed += 1
    print(("all green", f"{failed} failed")[bool(failed)])
    raise SystemExit(bool(failed))
