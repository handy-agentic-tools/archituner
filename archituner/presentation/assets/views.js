function emptyState() {
  // The button is what is actionable and stays; the sentence that named which
  // filter emptied the view left with the other large labels and is the
  // Help's to carry now. The filters are still walked, because they are the
  // page's own test for whether there is anything to draw.
  // The mark axis is not blamed here: since walk row 3 took its checkboxes away
  // the only things that write it are the legend's isolate and the reset, and
  // neither can leave it empty.
  const blame = [];
  if (!filters.layer.size) blame.push("every layer");
  if (!filters.coverage.size) blame.push("both file-coverage values");
  if (filters.weight > Math.max(0, ...DATA.pairs.map(p => p.imports.length)))
    blame.push("edge weight ≥ " + filters.weight + ", above every realised pair");
  return blame.length
    ? "<p class='empty'><button data-reset='1'>show everything</button></p>"
    : "";
}

function drawMatrix() {
  // The header row's cells read vertically in a band that grows to fit the
  // whole name, so no name is truncated there: the title still carries the
  // full name to the hover, the way a pair's cell carries its own tooltip.
  let h = "<table id='matrix'><tr><th></th>";
  DATA.order.forEach(t => h += "<th title='" + esc(t) + "'>" + esc(t) + "</th>");
  h += "</tr>";
  DATA.order.forEach(s => {
    h += "<tr><th>" + esc(s) + "</th>";
    DATA.order.forEach(t => {
      if (s === t) { h += "<td class='diagonal'></td>"; return; }
      const p = pairAt[s + "->" + t];
      // A pair the payload leaves undecided still owns its cell: the grid counts
      // layer pairs, not decided ones, so the cell stands empty the way the
      // diagonal's does rather than the drawing stopping where the payload does.
      if (!p) { h += "<td></td>"; return; }
      // The same grid either way: what the cell carries is the reading, and the
      // reading is one at a time.
      const mark = changing() ? moveOf(s, t) : p.state;
      const glyph = changing() ? MOVED[mark] : GLYPH[p.state];
      const cls = mark + (pairVisible(p) ? "" : " hidden")
        + (sel("pair", s + "->" + t) ? " sel" : "");
      h += "<td class='" + cls + "' data-pair='" + esc(s) + "->" + esc(t) + "' title='"
        + esc(s) + " → " + esc(t) + ": " + esc(mark) + "'>" + esc(glyph) + "</td>";
    });
    h += "</tr>";
  });
  h += "</table>";
  return h;
}

__LAYERS_SCRIPT__

__NARROW_SCRIPT__

function drawFindings() {
  // Fact above, what produced it muted below - the same two-line shape a pair's
  // realising imports use, because a finding a reader cannot trace back to a
  // contract line or an import is a claim the page is making on its own.
  if (!DATA.findings.length) return "<p class='count'>no findings</p>";
  return "<ul>" + DATA.findings.map(f => "<li>" + esc(f.text)
    + "<br><span class='count'>from " + esc(f.produced_by) + "</span></li>").join("") + "</ul>";
}

__COVERAGE_SCRIPT__

function figureMembers(kind, id) {
  // What a figure counts, as the files it counts - so the detail panel can list
  // them and the reader can go on to any one of them. The pair figures went
  // with the view that drew them; a count that opens nothing has no button.
  if (kind === "fmove")
    return {title: id + " since the snapshot",
            files: DATA.files.filter(f => CHANGE.files[f.path] === id).map(f => f.path)};
  if (kind === "fdropped")
    return {title: "in no comparison",
            files: DATA.files.filter(f => !(f.path in CHANGE.files)).map(f => f.path)};
}

function sel(kind, id) { return selection && selection.kind === kind && selection.id === id; }

function drawHint() {
  // The panel's promise, in words that name no side: a narrow screen has
  // no edge for a panel to sit beside, so the click itself is what the
  // words explain. The wide page hides the line, and the hint stays one
  // line that answers the selection on screen.
  $(".hint").textContent = selection && selection.kind === "layer"
    ? "Click the box again to see the whole project."
    : "Click a box to see that layer.";
}

function drawView() {
  // The view's seat, drawn on its own and drawn by every path that changes
  // what stands in it: the selection, the filters and the reading all pass
  // through the one drawing below, so a change made anywhere lands the same
  // drawing everywhere.
  const empty = emptyState();
  // The layers view draws the phone's column under the width threshold the
  // stylesheet keys the phone dress on: one reading, one figure per width,
  // chosen at draw time so a resize crosses with one redraw.
  $("#view").innerHTML = empty || {matrix: drawMatrix,
    layers: PHONE.matches ? drawColumn : drawLayers,
    coverage: drawCov}[current]();
}

function draw() {
  $("#nav").innerHTML = views.map(v =>
    "<button class='" + (v === current ? "active" : "") + "' data-view='" + esc(v) + "'>"
    + esc(v) + "</button>").join("");
  drawView();
  drawTree();
  verdict();
  drawReading();
  drawLegend();
  drawAsk();
  drawCmd();
  drawHint();
  drawDetail();
}

// The seat's own resize redraws the view alone. The panel's handle widens
// the panel beside the drawing and the seat gives up the room, so the drag
// reaches the drawing here: the stack re-cuts itself by the width the
// handle took, never to the room the seat leaves, and the window moves the
// page the same way. Neither changes what any other region holds - the
// nav, the legend, the panel answer none of them - so neither pays for
// their redraw. The drawing replaces the seat's content and never the
// seat's own width, so the observer that fired once comes to rest. Asked
// only where a page opens: a script that reads the page without running it
// has no observer to wait on, and the drawing keeps the width it was laid
// out at.
if (globalThis.ResizeObserver)
  new ResizeObserver(() => drawView()).observe($("#view"));
