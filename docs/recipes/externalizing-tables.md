# Recipe: externalizing tables (self-externalizing wrappers)

**Question.** A manuscript builds two ways — *warm* (local: runs the analysis) and *cold/static*
(Overleaf, arXiv, a coauthor: renders committed artifacts, no data). How do I get every table out to a
committed `.tex` for the cold `\input` path, DRY-ly, without a fragile global hook that captures and
strips knitr's framed output?

**Status.** Promoted from the *black_education* deployment (2026-07-30). Supersedes the earlier
speculative draft of this recipe.

## The pattern: a table is a pinned artifact — the table writes its own file

A pinned *number* is a literal bound by reference to its source. A table is the same move one level up:
the analysis writes a **committed `.tex` fragment** and the manuscript binds to it **by reference** with
`\input`. The design question is *where the write happens.* Two patterns, both witnessed:

- **Explicit** — a helper called at the site with an out-path (`write_paper_table(model, "tab_x.tex")`).
  Simple; the path is visible but hand-typed, so it can typo or drift from the chunk.
- **Self-externalizing (recommended)** — push the write *into the table wrappers you already call*, and
  let each **self-name its file from the chunk label**. No out-path to maintain, and the name can't drift
  from the code that made it (see [derived-names-as-join-keys.md](derived-names-as-join-keys.md)).

### The self-externalizing wrapper

Your table wrappers (`star0` / `kable0` / `stargazer0` — whatever renders a table in your project) each
call one helper on the way out:

```r
externalize_table <- function(latex, label = knitr::opts_current$get("label")) {
  warm  <- isTRUE(get0("not_on_overleaf", ifnotfound = TRUE))   # the eval-gate flag (see chunks/01)
  shown <- !isFALSE(knitr::opts_current$get("include"))         # don't externalize a hidden table
  if (warm && shown && isTRUE(knitr::is_latex_output()) &&
      !is.null(label) && nzchar(label)) {
    writeLines(as.character(latex),
               here::here("tables", paste0(label, ".tex")))     # self-named from the chunk label
    assign(label, TRUE, envir = .tables_externalized)           # tell the coverage-net it's handled
  }
  invisible(latex)
}
```

The warm build writes `tables/<label>.tex` as a side effect of rendering; the cold build simply
`\input{tables/<label>.tex}`. The chunk hook shrinks to **cold-`\input` + a warm coverage-net**, and —
crucially — never returns knitr's raw framed output (see gotcha 4).

## Gotchas (the reason to read this instead of reinventing it)

1. **`include` guard.** Externalize only when `!isFALSE(opts_current$get("include"))`. Otherwise an
   `include=FALSE` (hidden) table still writes a file the cold hook `\input`s — so the static build
   *shows* a table the warm build hides. Silent divergence between modes.
2. **Coverage net.** A table built with a *bare* `knitr::kable()` (not your wrapper) won't self-externalize
   and then goes missing from the cold build. Keep a hook fallback that catches un-externalized tables,
   tracked via the `.tables_externalized` environment so it skips the ones the wrappers already handled.
3. **Clean LaTeX extraction.** `as.character()` on a kableExtra object yields clean LaTeX; a stargazer
   object must be captured via `capture.output()`.
4. **Never return raw framed output.** Returning knitr's framed `x` inline while writing a *stripped*
   version to file makes the two modes drift — an orphaned `\end{kframe}` broke every warm build for 8
   days. Produce the artifact *once* and have both modes consume that same production. This is the general
   invariant: see [single-source-of-artifact.md](single-source-of-artifact.md).

## Open questions

- **Reconcile the two patterns.** The explicit `write_paper_table()` variant lives in other projects
  (e.g. the panel-survey pipeline); a complete recipe should diff the two and say when each is preferable.
- **Table cells vs. the manifest.** A `\pin`ned in-text estimate and the same estimate in a table cell can
  arrive by two code paths — candidate: the wrapper also `pin_record()`s its headline cells.
- **Rounding / formatting ownership.** The fragment freezes formatting the way a pin freezes a displayed
  value — the same "decide the display once" discipline; worth stating explicitly.
- **Figures** are the same shape (`ggsave` a committed file + `\includegraphics`); they already obey
  single-source-of-artifact, which is *why* they never drifted.

## Provenance

Migrated from: black_education @ `d922f22` (wrappers) — `code/black_educ_packages.R`, hook in
`docs/black_education_2026-07-30.Rnw`, project guide `notes/table_style_guide.md`. First promoted:
2026-07-30. Wrapper names (`star0`/`kable0`) are project-local; the label-as-filename pattern is the
reusable part. *Second witness (panel-survey `write_paper_table()`) not yet reconciled.*
