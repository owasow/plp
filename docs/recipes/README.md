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
| [externalizing-tables.md](externalizing-tables.md) | How do I externalize every table to a committed `.tex`, DRY-ly, for a warm/cold dual-mode build? | promoted (black_education) |
| [single-source-of-artifact.md](single-source-of-artifact.md) | How do I keep a warm/cold dual-mode build from silently drifting? | promoted (black_education) |
| [derived-names-as-join-keys.md](derived-names-as-join-keys.md) | If I name an externalized artifact by its chunk label, am I losing provenance? | promoted (black_education) |
| [coauthor-surface.md](coauthor-surface.md) | How do I format the canonical `.Rnw` so coauthors in Overleaf Visual mode see prose, not code? | promoted (emotions-paper) |

*(These three came in together from one project pass — the tables mechanism, the invariant it depends on,
and the naming scheme that carries its provenance.)*

## Candidate recipes (not yet written)

- **Eval-gating on Overleaf** — which chunks to switch off, and how `pin()` carries the rest.
- **Retrofitting an existing manuscript** — finding the hand-typed numbers to pin.
- **The round-trip drift check** — the build flags a pinned value that no longer matches its source.
- **Figures** — largely covered by single-source-of-artifact; a short figure-specific recipe if it earns one.
