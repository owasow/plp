# Prompt: minimal visual chunks (move-only `.Rnw` refactor)

**Task it delegates:** shrink the visible code footprint of a canonical `.Rnw`
to two-line stubs so coauthors — especially in Overleaf Visual mode — see
prose, not code. Companion recipe: `../docs/recipes/coauthor-surface.md`.

**Why the constraints are strict:** the output-identity gate and the move-only
rule are what make this safe to delegate — the session cannot "improve" the
analysis while tidying it, and a dirty gate stops the work instead of being
absorbed.

---

```
The canonical manuscript in this project is the Sweave file (.Rnw) and it stays
canonical — coauthors will read and edit it directly, so I want the code
footprint in the prose file reduced to a reasonable minimum. Not invisible,
just not distracting. Refactor as follows, under the hard constraint that
rendered output is unchanged.

1. Externalize chunk bodies. Create a chunks.R file (place and name it to fit
   this repo's existing layout) holding every chunk body under knitr
   read_chunk markers (## ---- chunk-label). In the .Rnw, each chunk becomes a
   two-line stub: <<chunk-label>>= then @. Keep every label exactly as it is —
   caching and any cross-references depend on them.
2. One setup chunk at the top of the .Rnw: knitr::read_chunk("chunks.R") plus
   global chunk options set once (echo=FALSE, message=FALSE, warning=FALSE,
   and whatever this document currently repeats per-chunk), so per-stub option
   clutter disappears. Keep a per-chunk option only where it genuinely
   differs from the global default. Use knitr::opts_chunk[["set"]](...), not
   the dollar-sign form — a literal dollar sign in Overleaf-resident code
   garbles Visual mode.
3. Leave the inline layer alone: every \Sexpr call, and any pin()/manifest
   machinery, stays exactly as written. That is prose, not code.
4. Consolidate only obviously adjacent trivial chunks (back-to-back chunks
   with no prose between them). Do not reorder computation, rename anything,
   or change code semantics in any way. This is a move-only refactor.
5. Verification gate, non-negotiable: render before and after, extract text
   from both PDFs (pdftotext), and diff — the gate is zero hunks. If caching
   interferes, clear the cache and rebuild both sides. Report the diff result
   explicitly; if it is not clean, stop and show me the differences rather
   than adjusting anything to make them go away.
6. Commit in two steps — (a) the extraction, (b) any consolidation — so each
   is separately revertible.

Report back: chunk count before/after, lines of code removed from the .Rnw,
and the text-diff gate result.
```

---

*Provenance: emotions-paper deployment, 2026-08-20 — the prompt that produced
the stub de-clutter (50 of 62 stubs fully bare, gate clean; commits `e1cd0e2`,
`ce13d75` in that repo). The `[["set"]]` clause was added after the deployment
hit the Visual-mode dollar-sign hazard the same day.*
