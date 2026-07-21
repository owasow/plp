# Pragmatic Literate Programming — a how-to kit (work in progress)

*Cite your numbers: apply to your own reported results the provenance ethic you already apply to the literature.*

Turnkey companion to the PLP paper ("Cite Your Numbers"). It makes every number in a manuscript **computed and
cited** — a readable literal bound to a versioned source a build (or a reader) can check — without giving up
Overleaf, coauthors who don't run R, or a journal's plain-LaTeX pipeline.

## What's here
- `latex/plp.sty` — the `\pin` and `\hardcode` macros. Inert, pure LaTeX (Overleaf/arXiv/journal-safe): they
  render the value and nothing else, so the paper compiles whether or not the provenance is wired up.
- `chunks/` — copy-paste knitr/Sweave chunks:
  - `01-eval-gate.Rnw` — setup chunk that skips heavy analysis chunks where the data is absent (Overleaf).
  - `02-provenance-load.Rnw` — base-R load of `pin_provenance.csv`, defining `pin("handle")`.
  - `03-usage.Rnw` — the four ways to report a number in prose.
- `scripts/pin_record.R` — record a number + its provenance into `pin_provenance.csv` (the "bibfile for numbers").
- `prompts/` — read-only AI prompts (pre-adoption audit; retrofit). *(coming)*
- `examples/minimal/` — smallest end-to-end loop. *(coming)*

## The manifest (`pin_provenance.csv`)
One row per reported number: `handle, value, note, script, script_version, source, generated`. Plain CSV, so
R / Python / Stata / knitr / a spreadsheet / a human all read it, and git diffs answer "why did this number
move?" Full spec: `docs/provenance-file-spec.md`.

## Status
Prototype / WIP. The paper carries the doctrine; this repo is the implementation, filled in as it stabilizes.
License: TODO (see `LICENSE`).
