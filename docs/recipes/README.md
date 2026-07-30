# PLP recipes

How-to answers to PLP questions that come up in real projects — the **doctrine half** of the
kit. (The code half lives in `../../latex/`, `../../scripts/`, `../../chunks/`.)

## The write-back workflow

These recipes accumulate by *migration*. You hit a PLP question in a live project ("how should
I externalize this table?"), work out an answer there, then bring the generalized lesson **back
here**, so the next project — and the paper — inherits it. This folder is the single source of
truth; a lesson that lives only in one project's notes will drift out of sync with the others.

When you migrate an insight back:

1. Add or update a recipe here (one file per pattern).
2. Record which deployment it came from, so "why did this change?" is answerable later.
3. If it rises to paper-worthy doctrine, flag it for the manuscript too.

## Recipes

| recipe | question it answers | status |
|---|---|---|
| [externalizing-tables.md](externalizing-tables.md) | How do I get a table out of the analysis and into the manuscript, PLP-style? | draft — first migration |

## Candidate recipes (not yet written)

- **Eval-gating on Overleaf** — which chunks to switch off, and how `pin()` carries the rest.
- **Figures** — the `\includegraphics` analog of a pin (committed artifact + provenance).
- **Retrofitting an existing manuscript** — finding the hand-typed numbers to pin.
- **The round-trip drift check** — the build flags a pinned value that no longer matches its source.
