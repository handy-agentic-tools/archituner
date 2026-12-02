document.addEventListener("click", e => {
  const t = e.target.closest("[data-view],[data-pair],[data-layer],[data-file],[data-hit],"
    + "[data-isolate],[data-reset],[data-findings],[data-region],[data-reading],"
    + "[data-figure],[data-cmd]");
  if (!t) return;
  if (t.dataset.cmd) {
    asking = !asking;
    draw();
    // Opened focused, because an opener that costs a click and then wants a
    // second one before a key reaches the field is two interactions spent before
    // the search has begun, and journey 7's whole budget is two. Closed, focus
    // goes back to the control that was pressed - the redraw replaced the element
    // it was on, and focus left on nothing sends a keyboard reader to the top.
    $(asking ? "#search" : "#ask button").focus();
    return;
  }
  // Switching is switching, not adding: one reading replaces the other.
  if (t.dataset.reading) { reading = CHANGE ? t.dataset.reading : "state"; draw(); return; }
  // A whole redraw, not the panel alone: the selection moved, so the outlines
  // the last one left in the view have to go with it or the page shows a pair
  // marked as selected beside a panel showing something else.
  if (t.dataset.findings) { selection = {kind: "findings", id: "all"}; draw(); return; }
  if (t.dataset.reset) {
    filters.state = new Set(STATES); filters.layer = new Set(DATA.order);
    filters.outcome = new Set(MOVES);
    filters.coverage = new Set(["mapped", "unmapped"]); filters.weight = 0;
  }
  else if (t.dataset.isolate) {
    const [axis, value] = t.dataset.isolate.split(":");
    if (axis === "coverage") {
      const set = filters.coverage;
      if (set.size === 1 && set.has(value)) set.add("mapped").add("unmapped");
      else { set.clear(); set.add(value); }
      draw();
    } else isolate(axis, value);
    return;
  }
  else if (t.dataset.view) current = t.dataset.view;
  else if (t.dataset.pair) selection = {kind: "pair", id: t.dataset.pair};
  // The approved panel promises that Escape or a click on the box again
  // shows the whole project, so a click on the layer already held clears the
  // selection instead of setting it once more, and a click on another box
  // still moves it. Only the layer box: the promise sits on the layer's panel,
  // and a pair or a file has no reading in which the click that opened it
  // should close it. `sel` is the reader the views already outline with, so
  // the branch asks the same question the drawing asks and the two cannot
  // drift apart. The redraw below is the one Escape shares, so the outlines
  // the selection left in the view go with it here exactly as they go there:
  // two spellings, one behaviour.
  else if (t.dataset.layer) selection = sel("layer", t.dataset.layer) ? null : {kind: "layer", id: t.dataset.layer};
  else if (t.dataset.file) selection = {kind: "file", id: t.dataset.file};
  else if (t.dataset.region) selection = {kind: "region", id: t.dataset.region};
  else if (t.dataset.figure) selection = {kind: "figure", id: t.dataset.figure};
  else if (t.dataset.hit) {
    const [kind, ...rest] = t.dataset.hit.split(":");
    selection = {kind, id: rest.join(":")};
    // A hit selects what it names where the reader already is: a pair and a
    // layer are drawn in the view that owns them, a file is drawn in the
    // panel, so the view moves only for the first two and stays for the rest.
    current = {pair: "matrix", layer: "layers"}[kind] || current;
  }
  draw();
});
document.addEventListener("change", e => {
  const t = e.target;
  if (t.dataset && t.dataset.axis) {
    const set = filters[t.dataset.axis];
    t.checked ? set.add(t.value) : set.delete(t.value);
  } else if (t.id === "layerpick") {
    filters.layer = new Set(Array.from(t.selectedOptions).map(o => o.value));
  } else return;
  // Only for the two controls above. A text field fires `change` when it loses
  // focus having been edited, and the focus a search result takes is that loss:
  // a redraw here rebuilt the row and destroyed the result between the reader
  // pressing the mouse down and letting it up, so the hit was never clicked.
  // Harmless while the field was static markup a redraw never reached.
  draw();
});
document.addEventListener("input", e => {
  if (e.target.id === "minw") { filters.weight = +e.target.value || 0; draw(); return; }
  // The query is held rather than read off the field, because the field is built
  // with the row and a redraw would otherwise take what the reader typed with it.
  if (e.target.id !== "search") return;
  query = e.target.value;
  $("#results").innerHTML = hits();
});

document.addEventListener("keydown", e => {
  if (e.key !== "Escape") return;
  // uispec has the panel return to the whole project when the selection is
  // cleared, and nothing on the page could clear one: every branch above assigns
  // a selection and none assigns nothing. This is that path, and it adds no
  // visible control to the page. The panel's builder reads the selection, so
  // clearing it is what returns the panel to the overview.
  // With the caret in the search field the key clears the field instead, which is
  // what it means there and is the reason the branch is on the focused element
  // rather than on the key alone.
  // Guarded on the value, not on the field: an empty field has nothing to clear,
  // and a key that does nothing there would leave a reader whose caret is in the
  // search box with no way to shut the panel.
  if (e.target && e.target.id === "search" && e.target.value) {
    query = "";
    e.target.value = "";
    $("#results").innerHTML = "";
    return;
  }
  selection = null;
  draw();
});

// --- the panel's width -------------------------------------------------------
// The handle on the panel's left edge sets how wide the panel stands beside
// the drawing, by drag or by the arrow keys, and nothing else on the page
// does. It listens on itself and never on the document, so the keys it
// answers are the keys the handle itself holds: arrows typed in the search
// field move the caret and resize nothing. The width is written as the
// panel's own token on the root element, in the units the page measures in,
// so the stylesheet's one declaration spends it and the grounds and the
// phone dress answer it the way they answer the default. The bounds are the
// page's own geometry: the floor is the width the page opens at, and the cap
// leaves the main column its basis - the number the phone's threshold also
// keys on - so a wide panel never pushes the drawing under the stage it was
// opened for. None of those numbers is spelled here; they ride the splice
// from the model the way the drawing's geometry rides the payload.
const HANDLE = $("#panel-handle");
const ROOT = document.documentElement;
let panelW = __PANEL_MIN__;
const panelCap = () => Math.max(__PANEL_MIN__, window.innerWidth - __MAIN_BASIS__);
const setPanelW = w => {
  panelW = Math.min(Math.max(w, __PANEL_MIN__), panelCap());
  if (ROOT && ROOT.style)
    ROOT.style.setProperty("--panel-w", "calc(var(--u) * " + panelW + ")");
};
const keepPanelW = () => {
  // Kept in this browser and applied at the next open. Storage that refuses -
  // absent, disabled, or throwing on the read or on the write - is a default
  // width rather than an error on the page: the try answers the write here
  // and the read below alike, and a width that was not kept is still the
  // width the reader chose for this open.
  try { localStorage.setItem("panel-width", String(panelW)); } catch (e) {}
};
try {
  const kept = parseFloat(localStorage.getItem("panel-width"));
  if (Number.isFinite(kept)) setPanelW(kept);
} catch (e) {}
// Wired only where a page opens: a script that reads the page without
// running it hands out elements with no listeners and no root style, and the
// handle is inert there. At rest nothing is written either - no width was
// kept and none was dragged - so the page keeps the look its token declares
// until the reader chooses one.
if (HANDLE && HANDLE.addEventListener) {
  // The drag measures from where the pointer went down rather than where the
  // edge sits, so a grab that lands a little inside the strip still moves the
  // edge by exactly the distance travelled. Capture keeps the moves coming to
  // the handle once the drag has begun - over the drawing, over text - and
  // the drag's end is the one place the choice is kept: while it is held
  // nothing is stored, so a page closed mid-drag opens at the width it was
  // opened at, not at one it was on the way to.
  let grabAt = null, grabFrom = 0;
  const letGo = () => {
    if (grabAt === null) return;
    grabAt = null;
    keepPanelW();
  };
  HANDLE.addEventListener("pointerdown", e => {
    grabAt = e.clientX;
    grabFrom = panelW;
    HANDLE.setPointerCapture(e.pointerId);
    e.preventDefault();
  });
  HANDLE.addEventListener("pointermove", e => {
    if (grabAt !== null) setPanelW(grabFrom + grabAt - e.clientX);
  });
  HANDLE.addEventListener("pointerup", letGo);
  HANDLE.addEventListener("pointercancel", letGo);
  HANDLE.addEventListener("keydown", e => {
    if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
    setPanelW(panelW + (e.key === "ArrowLeft" ? __PANEL_STEP__ : -__PANEL_STEP__));
    e.preventDefault();
    keepPanelW();
  });
}

draw();
