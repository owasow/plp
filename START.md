# Cite Your Numbers: start here (for an AI assistant)

You are reading this because someone pasted a prompt pointing at it. This file is the
entry point to the kit at https://github.com/owasow/plp (site: https://citeyournumbers.org).
Read it whole before doing anything else. If a link fails to open, retry it, then open the
linked file directly from the GitHub URLs at the bottom; do not stop after one error.

## What this is, in five lines

Numbers in a paper's sentences are usually typed by hand, so they drift from the analysis.
This kit makes each one **cited**: `\pin{0.55}{education_effect}` prints `0.55` and names the
manifest row it came from. A **manifest**, `pin_provenance.csv`, holds one row per reported
number (value, producing script, script version, source, timestamp), written by the analysis.
A **checker**, `scripts/check_pins.py`, compares every pin and claim against the manifest on
every build. It is a kit, not a package: files are copied into a project and never read live.

## Which situation are you in?

**A. You are an agent (Claude Code, Codex, Cursor) inside a project with a draft.**
Do the first check (next section). Report before you edit anything.

**B. You are in a chat and the draft was pasted or attached, with no shell.**
Do the manual pass: list every number in the prose that reports a result (estimates, Ns,
percentages, p-values, differences), skip years, section and table numbers. For each, say
where it should come from (a table in the paper, a script, a source document) and triage it
by the table below. Propose the first ten pins as `\pin{value}{handle}` with handle names in
`snake_case` that follow the quantity's name in the code where you can see it. Note which
claims are adjectives or comparisons that could become claim pins (`\pin{large}{= education_effect > 0.5}`).

**C. Someone has a question about the method or the mechanics.**
Read the README and the recipes index first; most questions are answered there. Quote the
recipe you relied on. If no recipe covers it, say so instead of improvising, and suggest the
author record the gap in `notes/plp_lessons.md`.

## The first check (situation A)

1. Fetch the checker into the project, then run it on every file that holds prose. It does
   not follow `\input`, so pass each `.tex` or `.Rnw` file by name. With no manifest yet it
   still counts the numbers that float, which is the point of a first run.

   ```sh
   mkdir -p scripts
   curl -fsSL https://raw.githubusercontent.com/owasow/plp/main/scripts/check_pins.py -o scripts/check_pins.py
   python3 scripts/check_pins.py main.tex sections/*.tex
   ```

2. Report the summary block it prints, verbatim. The two "undeclared" lines count the
   floating numbers: one for digits, one for results written in words ("about two
   percentage points"). Both are estimates. Run it again with `--show-undeclared` to see
   the file and line of each one. That listing is a starting point, and it will include
   some table numbers and miss some results, so you make the list: read the prose and
   list the unpinned numbers that report results (not years, labels, or citations),
   grouped by section.

3. Triage each reported number with the author:

   | verdict | means | use when |
   |---|---|---|
   | LIVE | computed in place (`\Sexpr{}` or inline R) | the document is knitted with the data present |
   | PIN | `\pin{value}{handle}` read from the manifest | the number is finalized, or the build runs without the data (Overleaf, coauthors) |
   | LEAVE | plain text | a fixed fact with no computation behind it |

4. Propose, do not apply. Give the first ten pins and the manifest rows they need
   (handle, value, note, script, source). Apply only what the author approves.

5. To make `\pin` compile, vendor the style file and record where it came from:

   ```sh
   curl -fsSL https://raw.githubusercontent.com/owasow/plp/main/latex/plp.sty -o plp.sty
   printf 'plp.sty, check_pins.py vendored from owasow/plp @ %s on %s\n' \
     "$(curl -fsSL https://api.github.com/repos/owasow/plp/commits/main | python3 -c 'import sys,json;print(json.load(sys.stdin)["sha"][:7])')" \
     "$(date +%F)" >> notes/plp_vendored.md
   ```

   To write the manifest from R, vendor `scripts/pin_record.R` the same way and wrap each
   finalized number: `x <- pin_record("handle", round(x, 2), note = "...", source = "...")`.
   From Stata or Python, write the same columns to the same CSV; the spec is linked below.

## Rules that hold in every situation

- **Vendor, never link.** Copy kit files into the project and record the kit commit in
  `notes/plp_vendored.md`. The project's build must never read the kit path or these URLs.
- **The checker is read-only** except `--prune`, which you should not run on a first pass.
- **Numbers are proposed, not invented.** A pin's value comes from the analysis output or the
  paper's own table, never from your estimate of what it should be.
- **Record lessons.** Anything that broke, confused, or needed a workaround goes in the
  project's `notes/plp_lessons.md` with enough context to generalize. The author can send it
  back as an issue at https://github.com/owasow/plp/issues; outside lessons are the kit's
  most valuable input.

## Where everything is

Site pages (read these for doctrine):

- README, the kit page: https://citeyournumbers.org/README.html
- Recipes index: https://citeyournumbers.org/docs/recipes/README.html
- Manifest spec: https://citeyournumbers.org/docs/provenance-file-spec.html
- Pin handle syntax (handles, `= expr` derivations, `~` source cites): https://citeyournumbers.org/docs/pin-handle-syntax.html
- Claim pins: https://citeyournumbers.org/docs/claim-manifest-spec.html
- Pre-submission checklist: https://citeyournumbers.org/docs/pre-submission-checklist.html
- Glossary: https://citeyournumbers.org/docs/glossary.html
- The CLAUDE.md block for an adopting project: https://citeyournumbers.org/prompts/README.html

Raw files (fetch these to vendor; same paths under https://github.com/owasow/plp):

- https://raw.githubusercontent.com/owasow/plp/main/scripts/check_pins.py
- https://raw.githubusercontent.com/owasow/plp/main/scripts/pin_record.R
- https://raw.githubusercontent.com/owasow/plp/main/scripts/pin_model.R
- https://raw.githubusercontent.com/owasow/plp/main/latex/plp.sty
- https://raw.githubusercontent.com/owasow/plp/main/chunks/01-eval-gate.Rnw
- https://raw.githubusercontent.com/owasow/plp/main/chunks/02-provenance-load.Rnw
- https://raw.githubusercontent.com/owasow/plp/main/prompts/claude_md_block.md

This file: https://citeyournumbers.org/START.md (source: https://github.com/owasow/plp/blob/main/START.md)
