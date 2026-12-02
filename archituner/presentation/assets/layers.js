__L__ The stage's natural width, held once for every re-cut below: the
__L__ width the reader gives the panel changes with each drag of its
__L__ handle, and the cut is always measured against the width the model
__L__ laid out. The name column's floor and the mono face's per-glyph
__L__ advance, at the dense size the names wear, ride the splice beside it.
const NATURAL = DATA.stack.width;

function drawLayers() {
  __L__ Decision 12: a stack in dependency order with every drawn pair one
  __L__ right-angled wire - an exit dock on the source's edge, its own lane in
  __L__ the left band, an entry dock with the arrow on the target's edge. An
  __L__ allowed pair runs left, solid where realised and dashed where nothing
  __L__ realises it; a realised forbidden pair runs right, mirrored on the
  __L__ boxes' right edge, so a divergence is found by position alone. Silence
  __L__ is not drawn - wires for the pairs where nothing happens would bury
  __L__ the ones where something does. The layout is a function of the order
  __L__ alone, so two runs draw one picture and the change reading can be laid
  __L__ over it. None of those numbers is computed here: the geometry rides
  __L__ the payload, stack_layout having laid the stage out once. What stays
  __L__ here is what the reader does to that shape - which pairs the filters
  __L__ leave visible - not the geometry.
  const shown = DATA.pairs.filter(p => p.state !== "silence" && pairVisible(p));

  __L__ The stage narrows by exactly the width the reader gave the panel,
  __L__ so the panel a reader widens never covers a number while a page
  __L__ nobody has widened keeps the drawing the model laid out, sideways
  __L__ scroll and all: the room taken is the panel's chosen excess over the
  __L__ width the page opens at, read off panelW - the width the handle's
  __L__ own part of this one script holds, written before the first drawing
  __L__ runs - and never off the seat, whose shortfall a page whose natural
  __L__ stage outgrew it owned before the panel was ever dragged and is not
  __L__ the panel's to take back. Whatever is taken comes out of the name
  __L__ column alone - the four number columns, the left band and every
  __L__ margin keep the widths the model laid out, and the boxes' right
  __L__ edge, the divergence band and the header row ride left by exactly
  __L__ the room taken. The name column gives only down to its floor; a
  __L__ panel dragged past that leaves the drawing scrolling sideways as it
  __L__ always did, and nothing is ever scaled - a drawing squeezed to its
  __L__ column takes its labels down with it. A name that no longer fits is
  __L__ cut at the mono face's own per-glyph advance and carries the
  __L__ ellipsis, its whole self riding the box's title the way a column
  __L__ header's and a region's do.
  const narrow = Math.min(Math.max(panelW - __PANEL_MIN__, 0), __GIVE__);
  __L__ The re-cut is written back into the figure the stage's tag asks for,
  __L__ so the width the tag names is the width on screen; the cut itself is
  __L__ always taken from the natural width held once, never from the width
  __L__ a last cut left, so cuts do not compound draw over draw.
  DATA.stack.width = NATURAL - narrow;

  let wires = "";
  const pairId = p => esc(p.source) + "->" + esc(p.target);
  shown.forEach(p => {
    const c = DATA.stack.wires[p.source + "->" + p.target];
    __L__ Where a wire runs is the drawing's shape and stays put in both
    __L__ readings; what it is drawn in is the reading. In the change reading
    __L__ the state's own dash and weight go with it, so the wire answers one
    __L__ question.
    const mark = changing() ? moveOf(p.source, p.target) : p.state;
    __L__ uxspec: one selection, and each view renders it in that view's own
    __L__ terms. A selected LAYER is a claim about its edges too, so the wires
    __L__ that do not touch it recede - the only way a single edge can be
    __L__ followed at nineteen nodes.
    const touched = !selection || selection.kind !== "layer"
      || p.source === selection.id || p.target === selection.id;
    const cls = "wire " + mark + (sel("pair", p.source + "->" + p.target) ? " sel" : "")
      + (touched ? "" : " aside");
    __L__ The run: out of the source's edge, squared over each standing lane it
    __L__ passes - never bent through a curve - down its own lane, and in to
    __L__ the target's edge the same way. The hops arrive in the order the run
    __L__ passes them, so the path walks the band monotonically whichever side
    __L__ of the boxes the wire runs on.
    __L__ The divergence band is drawn from the boxes' right edge, so it is
    __L__ the one part of the wiring that moves when the stage narrows: its
    __L__ docks, lanes and hops ride left by the room the name column gave,
    __L__ while the left band stands where the model put it. One copy per
    __L__ wire, shifted or not, and the run below spells no case of its own.
    const aside = p.state === "divergence" ? narrow : 0;
    const run = {x: c.x - aside, l: c.l - aside, a: c.a, b: c.b, my: c.my,
                 hops_out: c.hops_out.map(x => x - aside),
                 hops_in: c.hops_in.map(x => x - aside)};
    const away = run.x > run.l ? 1 : -1;
    __L__ The wire is an arrow: its head lands on the layer being used and
    __L__ spends the mark's own colour, so the divergence side keeps its band
    __L__ and its weight and still answers the one question a wire is drawn
    __L__ to answer - which layer is used here. The wire is one group that
    __L__ answers its pair everywhere on it: the glyph travels with the path
    __L__ and stands again at the middle of the lane, the mark a hue-blind
    __L__ reader reads instead.
    wires += "<g class='" + cls + "' data-pair='" + pairId(p) + "'>"
      + "<path d='M " + run.x + " " + run.a
      + run.hops_out.map(x => " H " + (x + away * DATA.stack.hop) + " V " + (run.a - DATA.stack.hop)
        + " H " + (x - away * DATA.stack.hop) + " V " + run.a).join("")
      + " H " + run.l + " V " + run.b
      + run.hops_in.map(x => " H " + (x - away * DATA.stack.hop) + " V " + (run.b - DATA.stack.hop)
        + " H " + (x + away * DATA.stack.hop) + " V " + run.b).join("")
      + " H " + run.x + "' marker-end='url(#" + mark + ")' data-pair='" + pairId(p) + "'>"
      + GLYPH[p.state] + "<title>" + esc(p.source) + " → " + esc(p.target)
      + ": " + esc(mark) + "</title></path>"
      + "<text x='" + run.l + "' y='" + run.my + "' text-anchor='middle'>" + GLYPH[p.state]
      + "</text></g>";
  });

  __L__ A header row above the stack names the four columns once, muted, each
  __L__ label centred over the cells that carry its values.
  let head = "";
  ["files", "uses", "used by", "chain"].forEach((label, k) => {
    head += "<text class='head' x='" + (DATA.stack.centres[k] - narrow) + "' y='" + DATA.stack.head_y
      + "' text-anchor='middle'>" + esc(label) + "</text>";
  });

  let nodes = "";
  DATA.stack.nodes.forEach(n => {
    const layer = DATA.layers.find(l => l.name === n.name);
    const vacant = layer.files.length === 0;
    const move = changing() ? LAYER_MOVE[n.name] : null;
    __L__ A box says only its layer's own last name segment: its indented
    __L__ place under the parent already says whose child it is, and the
    __L__ group's title carries the full dotted name to the hover. The name
    __L__ is one string with its move glyph before it, and the cut judges
    __L__ that whole string: the glyph costs the same advance every
    __L__ character costs, and a name that lost characters to the panel
    __L__ carries its whole self in the box's title, given back on the hover
    __L__ the way the page's other shapes give theirs. The count of
    __L__ characters that fit is floored at one, so the narrowest column a
    __L__ name may sit in still shows the ellipsis rather than nothing.
    const whole = (move ? MOVED[move] + " " : "") + n.name.split(".").pop();
    const fits = Math.floor((n.width - narrow - DATA.stack.cell * 4 - __INSET__) / __ADVANCE__);
    const cut = whole.length > fits
      ? whole.slice(0, Math.max(1, fits - 1)) + "…" : whole;
    nodes += "<g class='node" + (sel("layer", n.name) ? " sel" : "") + (vacant ? " vacant" : "")
      + (move ? " " + move : "") + "' data-layer='" + esc(n.name) + "'>"
      + "<title>" + esc(n.name) + "</title>"
      + "<rect x='" + n.x + "' y='" + n.y + "' width='" + (n.width - narrow)
      + "' height='" + n.height + "'/>"
      + "<text x='" + (n.x + __INSET__) + "' y='" + (n.y + n.height / 2 + __DROP__) + "'>"
      + esc(cut) + "</text>";
    __L__ Four equal cells at the box's right, a hairline between them, each
    __L__ value centred under its header: files, uses, used by, and the chain
    __L__ from the entry layer - a dash where no chain reaches it. A zero and a
    __L__ dash sit muted, the quietest answers.
    const vals = [layer.files.length, layer.uses.length, layer.used_by.length,
                  layer.chain === null ? "–" : layer.chain];
    vals.forEach((v, k) => {
      const x0 = n.x + n.width - narrow - DATA.stack.cell * (4 - k);
      const dim = (v === 0 && k < 3) || v === "–";
      nodes += "<line x1='" + (x0 + __NUDGE__) + "' y1='" + n.y + "' x2='" + (x0 + __NUDGE__)
        + "' y2='" + (n.y + n.height) + "'/>"
        + "<text" + (dim ? " class='dim'" : "") + " x='" + (DATA.stack.centres[k] - narrow)
        + "' y='" + (n.y + n.height / 2 + __DROP__) + "' text-anchor='middle'>" + esc(v) + "</text>";
    });
    nodes += "</g>";
  });

  __L__ The caption this view used to carry below the drawing is gone: the
  __L__ question it answered left the page with the other large labels and is
  __L__ the Help's to carry now.
  __L__ The stage's own width and height are asked on the tag, the width the
  __L__ re-cut left in the figure: the drawing stands at the size it was cut
  __L__ to and the stylesheet sizes it to nothing - a drawing scaled to its
  __L__ column scales its labels with it, and on a wide screen they came out
  __L__ tiny.
  __L__ The heads are defined beside the wires they end, one per stroke colour
  __L__ the wires carry, so no filter shows a head the reading does not explain.
  __L__ The head's path spends its mark's own token from the sheet rather than
  __L__ the tag: paint grammar resolves no var(). userSpaceOnUse sizes a head
  __L__ in the drawing's own units, never a multiple of a stroke the emphasis
  __L__ rules thicken: six user units, the reference point at the tip.
  return "<svg id='stack' width='" + DATA.stack.width + "' height='" + DATA.stack.height
    + "' viewBox='0 0 " + DATA.stack.width + " " + DATA.stack.height + "'>"
    + "<defs>" + __ARROWS__ + "</defs>" + head + wires + nodes + "</svg>";
}