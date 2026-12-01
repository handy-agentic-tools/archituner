---
name: architecture-audit
description: Audits a project's ARCHITECTURE.md from both sides - the roast loop over the contract file itself, "review / roast my ARCHITECTURE.md", "roastni našu ARCHITECTURE.md", and the semantic pass over the codebase for the drift no import scan proves - responsibility leaks, boundary evasion, unclaimed files. Before a release the Architect also runs the roast unprompted, on the release branch's ARCHITECTURE.md. architect routes the procedures and loads this skill; the format they judge against is architecture-md's, and designing, ruling on or validating a contract is architect's.
---

# architecture-audit

## What this skill owns

**Read `references/roast.md` before the first spawn of the roast loop, rather than reconstructing the round from memory.** The loop's merge, declines, re-spawn and exit condition live there and nowhere else.

**Hand `references/semantic-audit.md` to the semantic subagent as its prompt, whole and unchanged.** The pass owns the drift categories, the WARN and UNCLAIMED row shapes and the closing counts, and the audit report template `architect` carries receives those rows as written.

**Judge in either pass against the format the `architecture-md` skill owns, never against a reconstruction of it from memory.** The reviewer brief and the semantic prompt each carry their own way of reaching it, and neither needs it restated here.

`architect` routes the four procedures - its procedure 2 roasts the contract, its procedure 4 validates the code - and loads this skill for the two passes that read and judge: the roast loop over the contract file, and the semantic pass over the codebase.

## The run before a release

**Before the Publisher prepares a release, the Architect runs procedure 2's roast on the release branch's ARCHITECTURE.md, exactly as `references/roast.md` and the `architect` skill specify it - two reviewers as two agents, the SHAPE and MECHANICS lenses, every spawn pinned `agent-tier: standard` - with one addition: every spawned agent starts with a clean context.** A roast that runs only when somebody asks never runs, and a release is the one moment the whole contract ships as one file; the clean context keeps a reviewer from inheriting the session that wrote the prose it judges.

**Carry the run's findings into the release PR as a list the owner sees, whole, never summarised to 'no action'.** The list is the run's deliverable, and a summary that files nothing is the cheapest way to pass the step without meeting its intent.

**Report the contract's lines and bytes against a budget of 500 lines and 36 KB, and read an overshoot as a finding for the owner to judge - never a failure, never a check the CLI enforces.** The budget comes from the only contracts there are to measure, this tool's own: 427 lines and about 30 KB, 439 and about 32 KB as the copy a release ships. That leaves today's contract room to grow a release at a time, and a contract half again bigger none of it.

## How another skill reaches these passes

**Reference this skill by name - `architecture-audit` - from any doc or brief that needs either pass, never a pasted copy of the loop or the prompt.** A pasted body drifts from the home the passes are edited in, and a spawner holding it runs a round nobody chose.
