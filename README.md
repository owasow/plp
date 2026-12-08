# Pragmatic Literate Programming — the how-to kit

*Cite your numbers: apply to your own reported results the provenance ethic you already apply to
the literature.*

The turnkey companion to the PLP paper (*Pin Your Numbers*). It makes every number in a
manuscript **computed and cited** — a readable literal bound to a versioned source that a build
(or a reader) can check — without giving up Overleaf, coauthors who don't run R, or a journal's
plain-LaTeX pipeline. This repo is the **single source of truth** for the macros, scripts, and
recommendations; projects copy *out* of it, and lessons learned in projects migrate *back* into it.

## Quickstart

Wire PLP into a manuscript in four moves (the [`examples/minimal/`](examples/minimal/) loop is a
runnable version of exactly this):

1. **Macros.** Put `latex/plp.sty` on your LaTeX path and add `\usepackage{plp}`. It defines
   `\pin{value}{handle}` and `\hardcode{value}{reason}` as inert LaTeX — the paper compiles with
   no R and no manifest present.
2. **Record.** In your analysis, wrap `scripts/pin_record.R`'s `pin_record()` around each
   finalized number. It writes one row to `pin_provenance.csv` **and returns the value**, so the
   number you record is the number you use.
3. **Load.** Add the `chunks/02-provenance-load` chunk to define `pin("handle")` — a base-R
   accessor that reads the manifest and fails loudly on a typo'd handle.
4. **Cite.** Report each number one of five ways along a stability continuum:

   | form | how | needs | when |
   |---|---|---|---|
   | **LIVE** | `` `r round(mean(x),2)` `` (Rmd) / `\Sexpr{...}` (Rnw) | the data | you're at home with the data present |
   | **WARM** | `` `r pin("mean_x")` `` / `\Sexpr{pin("mean_x")}` | the manifest | a light build (Overleaf) that can't run the analysis |
   | **PIN** | `\pin{3.24}{mean_x}` | nothing (pure LaTeX) | Overleaf, any text editor, submission: pure LaTeX, so the value is visible *and* checkable in the source |
   | **HARDCODE** | `\hardcode{0.05}{alpha}` | nothing | a deliberate, unlinked constant (greppable) |
   | **LEAVE** | plain text | nothing | a fixed fact with no computation behind it |

Start from [`examples/minimal/`](examples/minimal/): `Rscript analysis.R` then knit `report.Rmd`.

## What's here

- `latex/plp.sty` — the `\pin` and `\hardcode` macros. Inert, pure LaTeX (Overleaf/arXiv/journal-safe):
  they render the value and nothing else, so the paper compiles whether or not the provenance is wired up.
- `scripts/pin_record.R` — record a number + its provenance into `pin_provenance.csv` (the "bibfile for numbers").
- `chunks/` — copy-paste knitr/Sweave chunks:
  - `01-eval-gate.Rnw` — setup chunk that skips heavy analysis chunks where the data is absent (Overleaf).
  - `02-provenance-load.Rnw` — base-R load of `pin_provenance.csv`, defining `pin("handle")`.
  - `03-usage.Rnw` — the five ways to report a number in prose.
- `examples/minimal/` — the smallest end-to-end loop, in R Markdown (runnable; renders to PDF).
- `docs/recipes/` — how-to answers to PLP questions that recur across projects (see below);
  includes the conventions for adopting projects (vendoring, lesson capture, the hub sweep).
- `prompts/` — paste-ready AI session prompts: the CLAUDE.md install block (the `library(plp)`
  move) and delegable, gate-checked tasks like the minimal-visual-chunks refactor.
- `docs/provenance-file-spec.md` — the manifest schema (v0, beta). Start here.
- `docs/pin-handle-syntax.md` — the handle slot: manifest key, inline derivation (`=`), the full ladder.
- `docs/claim-manifest-spec.md` — verbal claims in the same manifest and the same `\pin` macro,
  dispatching on the predicate's return type (draft; no checker yet).
- `docs/manifest-as-review-interface.md` — the reader's side: what a shipped manifest gives a
  referee, editor, or replicator, and what to ask journals for (draft).
- `docs/pre-submission-checklist.qmd` — ten checks you can run by hand, each marked with
  what citing your numbers would automate. Statistics are read from `data/audit_manifest.csv`. The long form lives in
  `Research_Overview/Resources/cite_your_numbers_presubmission_checklist.md`.
- `prompts/` — read-only AI prompts (pre-adoption audit; retrofit). *(coming)*

## The manifest (`pin_provenance.csv`)

One row per reported number: `handle, value, note, script, script_version, source, generated`. Plain
CSV, so R / Python / Stata / knitr / a spreadsheet / a human all read it, and git diffs answer "why
did this number move?" Full spec: [`docs/provenance-file-spec.md`](docs/provenance-file-spec.md).

## Recipes & the write-back workflow

The kit is two-directional. Code flows *out* (copy the macros, the recorder, the chunks). Doctrine
flows *back*: when a live project raises a PLP question — *how do I externalize a table? how do I
make the paper build on Overleaf without the data?* — you solve it there and migrate the generalized answer into
[`docs/recipes/`](docs/recipes/), so the next project and the paper inherit it. Recipes are the home
for those accumulated recommendations; keeping them here is what stops the same lesson from drifting
across three project folders. See [`docs/recipes/README.md`](docs/recipes/README.md).

## `.Rmd` vs `.Rnw`

The kit's chunks are written as knitr `.Rnw` (Sweave) snippets, but the pattern is the same in R
Markdown. What differs: the **LIVE** and **WARM** forms use `\Sexpr{...}` in `.Rnw` and inline
`` `r ...` `` in `.Rmd`. What's identical: the cold `\pin{value}{handle}` literal, `\hardcode{}{}`,
`plp.sty`, `pin_record()`, and the manifest all transfer verbatim (`\pin`/`\hardcode` are raw LaTeX,
so they drop straight into `.Rmd` → PDF output). Wire `plp.sty` into an `.Rmd` via the YAML header
(`output: pdf_document: includes: in_header:`). See [`examples/minimal/`](examples/minimal/).

## Status

Prototype / WIP. The paper carries the doctrine; this repo is the implementation, filled in as it
stabilizes. License: TODO (see `LICENSE`).
