# Changelog

## Unreleased

## 0.2.3 - 2026-12-02

A patch release for the page: a sublayer's box shows its own name, the reading toggle reads now and what changed, and the panel's width follows a drag handle.

- A sublayer's box in the stack and the phone column shows only its own last name, with the full dotted name in its hover title; a top-level layer's box is unchanged, and only the label changes - the click, the search, the panel and the matrix still carry the full name.
- The reading toggle's buttons read now and what changed; with no snapshot stored the toggle is not on the page at all - no dimmed button, no tooltip, no "no baseline stored" - and the page opens on now; "since the stored baseline" becomes "since the snapshot" on the pair, layer and file panels and the coverage view, while the `--baseline` flag, the JSON and the terminal report keep the word baseline.
- The panel's width is the reader's: a handle on the panel's left edge widens or narrows it by drag or with the arrow keys while the handle holds focus, between the width the page opens at and the room that keeps the main column its own basis; the width chosen stays in this browser and the page opens at it again, storage that fails or is absent leaves the default without an error, the narrow page carries no handle, and the page at rest looks as it did. Widening the panel narrows the layers stack beside it rather than covering its numbers: the stack gives up exactly the room the panel gained over the width the page opens at, never more, so a page nobody has widened keeps its natural stack, sideways scroll and all, whatever width its window leaves; the four number columns, the wire bands and every margin keep their widths while the boxes' name column gives up that room, a name that no longer fits is cut with an ellipsis and carries its whole self on the hover, the divergence band and the header row ride left with the boxes' right edge, and the drawing is re-cut, never scaled - down to the name column's floor, past which the drawing scrolls sideways as before. The coverage treemap already scaled to its column and is unchanged; the pair matrix cannot narrow - its squares are the token they are and its names sit on one line - and keeps the sideways scroll it had.

## 0.2.2 - 2026-11-28

A patch release: the check names more undeclared layers, the matrix keeps its squares, and the page's style and script ship as files.

- Style and script no longer live as strings in Python modules: each sheet and script the page and the rejection page carry is a .css or .js file under `archituner/presentation/assets/`, read at build time and shipped with the package, so the artifact stays self-contained while its style and script are text their own tools can check; the rendered page is unchanged, byte for byte apart from the shape measures of the modules themselves.
- `--report` names a Boundaries line whose layer the contract does not declare, in either direction, and its edge is not drawn; before, such a line went unmentioned and its edge was drawn.
- `--report` names a Boundaries line with a star for its target (`ghost -> *`) whose layer before the star the contract does not declare, and its edges are not drawn; before, such a line drew its edges without checking that layer name.
- Every cell of the pair matrix is the same square, whatever the length of the layer names: a column header no longer widens its column - it reads vertically in a band of its own that grows to fit the whole layer name - and a row name stays on one line, so neither a long nor a wrapping name can stretch a cell.
- The `architecture-audit` skill runs before every release: the Architect roasts the release branch's ARCHITECTURE.md as procedure 2 specifies it, every spawned agent given a clean context, before the Publisher prepares the release, the findings land in the release PR as a list the owner sees whole, and the run reports the contract's lines and bytes against a budget of 500 lines and 36 KB that the owner judges and no check enforces.

## 0.2.1 - 2026-11-18

A patch release: the check resolves more imports, and the layers stack shows sublayers.

- Imports from outside a declared package root and imports into a layer named like a standard-library module are now resolved, so a forbid edge out of a test layer or into e.g. a `math` layer is checked (they were reported as absences they were not); a bare `import math` still means the standard library.
- The layers stack places each sublayer directly below its parent, indented one step, in the wide stack and the narrow column alike; parents keep the dependency order and one parent's sublayers keep the order the contract declares them in, while the report and `--json` keep the dependency order whole.

## 0.2.0 - 2026-11-11

A minor release: the interactive page ships, written with `-o`.

- `archituner ARCHITECTURE.md -o <file>` writes the whole reading as one self-contained page and prints the counts on stdout; the page opens on the layers stack, the pair matrix and the coverage treemap are the other views, and a panel beside them carries the all files tab and the whole-project numbers - the longest chain, the connections in use, the layer the most others rely on; search still reaches every file, `-o` accepts the narrowing flags and ignores them, a bare run stays the check, and `--json` prints the same bytes as before.
- The layers stack draws right-angled wires: every drawn pair is one orthogonal path - an exit dock on its source's edge, its own seated lane, squared hops over the standing lanes, an entry dock with the arrow in the mark's own colour, and the state's glyph at the middle of the lane, the wire answering its pair everywhere on it - divergences mirrored in a right band drawn only when one is, the change reading's wire in its move's own stroke, and no curved arc at any width; the stage draws at its natural size on every width, so its labels hold the dense size on every screen, and the phone's column carries the same wires in one band beside two-row boxes.
- The page opens for a phone: under the main column's own width the stack is one column of two-row boxes with the uses arrows as one bus in the left gutter, the legend and controls bands are bounded so the drawing starts on the first screen, the panel rises as a sheet from the bottom edge carrying its own close cross and the picked box lifted above it, and a hint names what a click does in words that name no side; the wide page keeps the layout it had.
- Every dimension on the page is a token computed from one base unit: the type, the spacing, the strokes, the dashes and the corners all derive from it, so the page follows the browser's font-size setting and shrinks on a narrow viewport; every clickable target answers the pointer with a hover, and the native controls show a focus ring; the buttons share one idiom, and the page a refused contract earns carries the two grounds and wears the page's own typeface.
- The legend holds a not-compared key, the stack a header row and vacant boxes, the change reading's marks sit on the stack and a coverage region names its worst move, every selection's panel opens with the move, and the coverage view carries its own empty line beside the reset.
- When a search finds more records than the eight its row shows, the row says how many: the results row ends with "8 of N", so the cap at eight no longer reads as the whole match; Escape clears the search field first.
- All large explanatory labels are gone from the page: the sentence that opened each view, the empty-state sentence, the provenance and dropped-pair lines, the coverage caption and tally sentence, the panel hint and panel captions, and every move explanation leave the page for the Help; the verdict headline, control names, values, aria-labels and tooltips stay.
- A name holding an apostrophe, an ampersand, a less-than or a quote no longer truncates the page: every measured name reaches its attribute and its text through one escape, so the page shows it whole and a click on it selects what it names.
## 0.1.3 - 2026-11-07

A patch release: the check gets stricter.

- A Python file no layer claims now fails `--check` when it sits in a directory holding a claimed file, imports a claimed file or is imported by one, so a project that passed on 0.1.2 can fail on 0.1.3: the check names the file, and the way out is claiming it into a layer or listing it under `ignore` in ARCHITECTURE.md to declare it an exception.

## 0.1.2 - 2026-10-30

A patch release: one fix to the check.

- An import of a module that is not in the tree no longer counts as an edge to its parent package, so a guarded import of a package a release leaves out is not a divergence.

## 0.1.1 - 2026-10-28

A patch release: two fixes to the check.

- `--file` reads a leading `./`, repeated slashes, an absolute path inside the tree and a directory with or without its trailing slash as the file or files they name, and a path that is neither on disk nor in git's `HEAD` or index is a finding, so a typo no longer passes the gate.
- The sibling scan no longer counts another checkout of the same project as a subscriber: a tree sharing the git common dir, the `remote.origin.url`, or a package root of this tree's contract is skipped.

## 0.1.0 - 2026-10-22

The first public release: archituner as a command-line tool for people and their coding agents.

### The check
- `archituner ARCHITECTURE.md` checks your code against the plan and exits 1 on any finding: an import across a forbidden pair, a limit breach, a glob that matches nothing, an `ignore` finding, a sublayer finding.
- Every deviation names the import lines, quotes the plan's reason for the rule, and gives the fix.
- `--file` checks only the files you name, so a pull request is judged on what it changed.

### The reading
- `--report` prints the whole reading: verdict, the four marks per pair of floors, the matrix, deviations, files no floor claims, per-file figures.
- `--report --format md` prints the same as Markdown, for a chat with your agent or a pull request comment.
- `--json` gives the whole reading as one document for agents and scripts, with each floor's `uses`, `used_by` and `chain`, and the longest chain of imports.
- `--baseline` stores a reading; later runs show what moved since.

### The plan
- `ARCHITECTURE.md`: floors as path globs, every ordered pair allowed or forbidden, a reason for every forbidden pair, a `limits` block for size, definitions, depth, cyclomatic and cognitive complexity and prose, `ignore`, sublayers.

### The agent skills
- Plugin `architect` (marketplace `archituner`) with seven skills that design, survey, review, hold and run the plan: `architect`, `architect-cli`, `architecture-md`, `architecture-cartograph`, `architecture-audit`, `architecture-democrat`, `architecture-autocrat`.
