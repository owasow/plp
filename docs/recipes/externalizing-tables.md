# Recipe: externalizing tables

**Question.** A regression or summary table is built by the analysis. How do I get it into the
manuscript the PLP way — so it renders without rerunning the analysis, survives Overleaf, and
stays checkable?

**Status.** Draft — first pass, generalized from the *emotions-paper* deployment. Refine as
later projects stress it.

## The pattern: a table is a pinned artifact

A pinned *number* is a committed literal bound by reference to its source. A table is the same
move one level up: the analysis writes a **committed `.tex` fragment**, and the manuscript binds
to it **by reference** with `\input` — never by pasting the table body into the prose.

1. **Generate.** The analysis script renders the table to a LaTeX fragment (stargazer,
   `kableExtra::save_kable()`, `xtable`, or a project helper such as `write_paper_table()`) and
   writes it into a tracked `tables/` directory — e.g. `tables/tbl_app_county.tex`. The fragment
   is the table/float itself, not a full document.
2. **Commit** the `.tex` fragment. Because it is text, git diffs it: a changed coefficient is a
   visible one-line diff — the table-level analog of a pinned number moving.
3. **Bind by reference** from the manuscript:
   ```latex
   \input{tables/tbl_app_county.tex}
   ```
   In a knitr `.Rnw`, an `include=FALSE` stub can regenerate the fragment locally when the data
   is present, then `\input` the committed copy — so Overleaf, which lacks the data, still
   compiles from the committed `.tex`.

The table now renders everywhere the fragment travels (Overleaf, arXiv, a coauthor's laptop),
with no data and no recompute — the pin guarantee, at table scope.

## Open questions (resolve as projects hit them)

- **Table cells vs. the manifest.** An in-text `\pin`ned estimate and the same estimate in a
  stargazer cell can arrive by two code paths. Do they get reconciled? (Candidate: the table
  generator also `pin_record()`s its headline cells, so the manifest covers both.)
- **Rounding / formatting ownership.** The fragment freezes formatting the way a pin freezes a
  displayed value — the same "decide the display once" discipline. Worth stating explicitly.
- **Figures** are the same shape (`\includegraphics` of a committed `.pdf`/`.png` + provenance).
  Probably a sibling recipe rather than part of this one.

## Provenance

Migrated from: emotions-paper deployment (analysis writes `tables/*.tex`; `main.Rnw` binds them
with `include=FALSE` stubs + `\input{tables/...}`). First written: 2026-07-30. *Verify the helper
name and paths against the current pipeline before treating this as settled.*
