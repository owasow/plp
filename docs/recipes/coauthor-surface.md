# Formatting for coauthors — making the canonical `.Rnw` readable in Overleaf Visual mode

**Question it answers:** my coauthors read and edit the canonical `.Rnw` directly in
Overleaf — much of the time in **Visual mode**, which typesets *everything in the
file*, chunk bodies included. How do I keep the document pleasant for them without
giving up literate structure?

## The principle

A literate manuscript that coauthors read has two audiences with opposite needs:
the machine wants the code near the prose; the coauthor wants the prose
unobstructed. The answer is **minimum Overleaf-resident code** — the `.Rnw`
carries only what must be there, and everything else lives in sourced files the
Overleaf project does not even contain.

## The mechanics

1. **Every analysis chunk is a two-line stub** (`<<label>>=` / `@`); bodies live in
   the analysis scripts under `## ---- label ----` read_chunk markers. One source
   of truth for code that staging documents can share.
2. **Global chunk options set once** in setup; a stub carries an option only when
   it genuinely differs (figure dimensions, `fig.keep`). In the originating
   deployment, 50 of 62 stubs went fully bare.
3. **The setup chunk shrinks to the minimum that switches heavy chunks off** — the only code that
   *must* run on Overleaf, because it is what turns every other chunk off there:
   the data-presence test, one `opts_chunk` call, one conditional `source()` of a
   build-setup file. Three lines. Captions, pipeline sourcing, and read_chunk
   registration all live in the sourced file, which stays out of the Overleaf
   project.

## Visual-mode character rules

- **No literal `$` in Overleaf-resident R code.** Visual mode reads `$` as opening
  math and swallows the rest of the chunk — `opts_chunk$set(...)` renders as
  garbled italic math through the closing `@`. The free fix: list access via
  `[[` — `knitr::opts_chunk[["set"]](...)` is `identical()` to `$set` and
  contains no math trigger. Generalize: any R a coauthor will scroll past avoids
  `$` and, where a costless substitute exists, other LaTeX-active characters.
- **Keep `\pin{}` (and any custom macro coauthors will see) out of `$...$`.**
  Visual mode chokes on macros inside math. A reported number rarely needs math
  mode at all: `\Sexpr{pin("acme_fear")}` bare, not `$\Sexpr{pin("acme_fear")}$`.
- **Comment prose is cheap; code is not.** Visual mode renders `%` comments as
  unobtrusive green text — a five-line doctrine comment above the setup chunk
  costs nothing, while five lines of R cost real goodwill. Explain in comments;
  compute in sourced files.

## The stale-buffer write-back hazard

An open Overleaf editor tab holds its buffer. After a git-bridge push from the
local side, that stale buffer can auto-save and register as a "web edit" that
**exactly reverts the push**. Protocol:

- refresh or close Overleaf tabs around syncs, and teach coauthors the
  refresh-after-sync habit at onboarding;
- treat a pulled web edit that precisely reverts a just-pushed change as a
  stale-buffer artifact — reject it (checkout) and re-push, rather than
  committing it as coauthor content;
- sync scripts should pull-for-review before any push, which is what catches
  the artifact in time.

## The acceptance gate

Any move-only refactor of a canonical document (stub extraction, option
consolidation) is verified by rendering before and after, extracting text from
both PDFs (`pdftotext`), and requiring a **zero-hunk diff**. Report the gate
result; never adjust output to make it pass.

## Lint candidates (not yet built)

`check_coauthor_surface()`: flag literal `$` in chunk bodies of the canonical
document, chunk bodies exceeding N lines, per-stub options that duplicate the
globals, and custom macros used inside math.

---

*Provenance: emotions-paper deployment, 2026-08 exhibit-integration sprint —
stub de-clutter and three-line setup (commits `e1cd0e2`, `ce13d75`, gates
clean), the `[["set"]]` fix, the math-mode `\pin` fix, and the stale-buffer
incident (that repo's `notes/DECISIONS.md`, 2026-08-20). Project-side write-up:
`notes/overleaf_visual_mode_coauthor_surface_2026-08-20.md`.*
