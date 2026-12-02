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
CAP = VIEWPORT - 560
START = VIEWPORT - DEFAULT
SEP = ("aria-orientation=vertical tabindex=0 aria-label=panel width"
       " title=panel width")
WIDEN = [{"op": "down", "x": START}, {"op": "move", "x": START - 80},
         {"op": "move", "x": START - 200}, {"op": "up", "x": START - 200}]
BOUNDS = [{"op": "down", "x": START}, {"op": "move", "x": 2000},
          {"op": "move", "x": 0}, {"op": "up", "x": 0}]
DRESS = {"cursor": True, "ring": True, "seat": True, "narrowSeat": True,
         "hidden": True, "panelW": True, "mainW": True}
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
const stored = {}, W = conf.innerWidth;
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
const sq = t => t.replace(/\s+/g, "");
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
globalThis.localStorage = {
  getItem: k => (k in stored ? stored[k] : null),
  setItem: (k, v) => { stored[k] = String(v); },
  removeItem: k => { delete stored[k]; },
};
const head = page.slice(0, page.indexOf("<script>")).replace(/"/g, "'");
const TAGS = /<([a-zA-Z][\w-]*)((?:\s[\w-]+='[^']*')*)/g,
  ATTS = /([\w-]+)='([^']*)'/g;
const seps = [];
let scan, one, first = null, sepTag = "div";
while ((scan = TAGS.exec(head))) {
  const attrs = {};
  while ((one = ATTS.exec(scan[2]))) attrs[one[1].toLowerCase()] = one[2];
  if (attrs.role !== "separator") continue;
  if (!first) { first = attrs; sepTag = scan[1].toLowerCase(); }
  seps.push(["aria-orientation", "tabindex", "aria-label", "title"]
    .map(n => n + "=" + (attrs[n] || "")).join(" "));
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
const step = one => fire((registry.some(r => r.type === "pointerdown")
    ? "pointer" : "mouse") + one.op,
  {clientX: one.x, buttons: one.op === "up" ? 0 : 1}, sep);
try { require("vm").runInThisContext(body); }
catch (e) { errors.push("open: " + e); }
const trace = [unitsNow()];
for (const one of conf.steps) {
  try { step(one); } catch (e) { errors.push(one.op + ": " + e); }
  trace.push(unitsNow());
}
const css = page.slice(page.indexOf("<style>") + 7,
  page.indexOf("</style>")).replace(/"/g, "'");
const RULES = /([^{}]+)\{([^{}]*)\}/g;
const pairsOf = text => {
  const out = [];
  let rule;
  while ((rule = RULES.exec(text))) out.push([rule[1].trim(), rule[2].trim()]);
  return out;
};
const narrowOf = text => {
  const open = text.indexOf("{", text.indexOf("@media (max-width:"));
  let depth = 1, end = open + 1;
  while (depth) { depth += (text[end] === "{") - (text[end] === "}"); end++; }
  return text.slice(open + 1, end - 1);
};
const hits = (rules, who, want, marked) => {
  if (!who) return false;
  return rules.some(pair => sq(pair[1]).includes(want)
    && (!marked || pair[0].includes(marked)) && matches(pair[0], who));
};
const rules = pairsOf(css), inner = pairsOf(narrowOf(css));
const seat = {tag: "div", id: "detail", classes: [], attrs: {id: "detail"}};
const dress = {
  cursor: hits(rules, sep, "cursor:col-resize")
    || hits(rules, sep, "cursor:ew-resize"),
  ring: hits(rules, sep, "outline:var(--focus-ring)solidvar(--selected)",
    ":focus-visible"),
  seat: hits(rules, seat, "flex:00var(--panel-w)"),
  narrowSeat: hits(inner, seat, "flex:00100%"),
  hidden: hits(inner, sep, "display:none"),
  panelW: sq(css).includes("--panel-w:calc(var(--u)*320)"),
  mainW: sq(css).includes("--main-w:calc(var(--u)*560)"),
};
process.stdout.write(JSON.stringify({errors, trace, stored, seps, dress}));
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


def scenario(home, page_path, steps):
    conf = json.dumps({"steps": steps, "innerWidth": VIEWPORT})
    done = subprocess.run(["node", "-", page_path, conf], input=HARNESS,
                          cwd=home, capture_output=True, text=True,
                          timeout=120)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_the_wide_page_carries_one_handle_ready_to_drag():
    with tempfile.TemporaryDirectory() as home:
        report = scenario(home, render(home), [])
    assert report["seps"] == [SEP], report["seps"]
    assert report["trace"] == [DEFAULT], report["trace"]
    assert report["errors"] == [], report["errors"]


def test_dragging_the_handle_sets_the_width_within_the_floor_and_the_cap():
    with tempfile.TemporaryDirectory() as home:
        page_path = render(home)
        wide = scenario(home, page_path, WIDEN)
        held = scenario(home, page_path, BOUNDS)
    assert wide["trace"] == [DEFAULT, DEFAULT, DEFAULT + 80, DEFAULT + 200,
                             DEFAULT + 200], wide["trace"]
    assert any(str(DEFAULT + 200) in one for one in wide["stored"].values()), \
        wide["stored"]
    assert wide["errors"] == held["errors"] == [], (wide["errors"],
                                                    held["errors"])
    assert held["trace"][1] == DEFAULT, held["trace"]
    assert held["trace"][2] == DEFAULT, held["trace"]
    assert DEFAULT < held["trace"][3] <= CAP, held["trace"]
    assert held["trace"][3] == held["trace"][4], held["trace"]


def test_the_handle_wears_the_page_dress_and_leaves_the_phone_alone():
    with tempfile.TemporaryDirectory() as home:
        report = scenario(home, render(home), [])
    assert report["dress"] == DRESS, report["dress"]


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
