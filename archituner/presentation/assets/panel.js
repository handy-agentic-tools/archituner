function drawOverview() {
  const o = DATA.overview; const f = o.chain.figure, r = o.relied.figure;
  // One box serves both drawings, so the pair of them is written once: the
  // chain column and the relied-on bus spend the same box and the same
  // segment. The head rides the line whose end it marks, as the sketch's
  // own arrowheads do.
  const pbox = b => "<rect class='box' x='" + b.x + "' y='" + b.y
    + "' width='" + b.width + "' height='" + b.height + "'/>"
    + "<text x='" + (b.x + __NAME_INSET__) + "' y='" + (b.y + __NAME_BASE__) + "'>" + esc(b.name) + "</text>";
  const seg = (d, head) => "<path class='ln' d='" + d + "'" + (head
    ? " marker-end='url(#phead)'" : "") + "/>";
  // The meter the owner kept. Its fill is the share of the allowed
  // connections the code really uses, and the width travels in the payload
  // beside the count it is the share of, so the two cannot drift apart.
  let h = "<div class='block'><div class='head'>"
    + "<span class='label'>Connections in use</span><span>"
    + esc(o.connections.count) + "</span></div>"
    + "<div class='bar'><span style='width:" + o.connections.width
    + "%'></span></div></div>";
  // Drawings 1:1, never stretched past the width they travelled in, so the
  // text in them stays the dense size. The head is declared once, on the
  // first drawing; a marker is named in the document, not owned by one svg.
  // The caption under each drawing left with the other large labels; its
  // words still name the drawing, on the svg's own aria-label, where they
  // cost the layout nothing and a screen reader reads them whole.
  h += "<div class='block'><div class='head'><span class='label'>Longest chain"
    + "</span><span>" + esc(o.chain.count) + "</span></div>"
    + "<svg width='" + f.width + "' height='" + f.height
    + "' viewBox='0 0 " + f.width + " " + f.height
    + "' role='img' aria-label='" + esc(o.chain.caption) + "'><defs>"
    + "<marker id='phead' markerUnits='userSpaceOnUse' markerWidth='6' markerHeight='6' orient='auto' refX='6' refY='3'><path d='M 0 0 L 6 3 L 0 6 Z' fill='var(--rule-strong)'/></marker>"
    + "</defs>" + f.boxes.map(pbox).join("")
    + f.arrows.map(a => seg("M " + a.x + " " + a.y1 + " V " + a.y2, true)).join("")
    + "</svg></div>";
  // The bus: every user joins one line and the line carries a single arrow
  // into the layer, so nothing crosses on the way down.
  h += "<div class='block'><div class='head'><span class='label'>Most relied on"
    + "</span><span>" + esc(o.relied.count) + "</span></div>"
    + "<svg width='" + r.width + "' height='" + r.height
    + "' viewBox='0 0 " + r.width + " " + r.height
    + "' role='img' aria-label='" + esc(o.relied.caption) + "'>"
    + r.users.map(pbox).join("")
    + r.joins.map(j => seg("M " + j.x1 + " " + j.y + " H " + j.x2)).join("")
    + seg("M " + r.bus.x + " " + r.bus.y1 + " V " + r.bus.y2)
    + seg("M " + r.arrow.x1 + " " + r.arrow.y + " H " + r.arrow.x2, true)
    + pbox(r.layer)
    + "</svg></div>";
  return h;
}
// The strip the sketch puts under the panel's heading: one tab per
  // card, overview and all files, and one card drawn at a time. The
  // choice belongs to the state it was made at, so it is kept beside
  // that state: the same state redrawn keeps it, a new state resets it,
  // and a selection empties the strip, its card being the selection's.
const PANEL_TABS = [["overview", "overview"], ["files", "all files"]];
let panelTab = PANEL_TABS[0][0], panelState = null;
function drawPanelTabs() {
  if (panelState !== selection) { panelState = selection; panelTab = PANEL_TABS[0][0]; }
  $("#panel-tabs").innerHTML = selection ? "" : PANEL_TABS.map(t =>
    "<button role='tab' data-panel-tab='" + esc(t[0]) + "' aria-selected='"
    + (panelTab === t[0]) + "'" + (panelTab === t[0] ? " class='on'" : "")
    + ">" + t[1] + (t[0] === "files"
      ? " <span class='count'>" + esc(DATA.files.length) + "</span>" : "")
    + "</button>").join("");
}

