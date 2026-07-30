# Recipe: keep dual-mode builds from drifting (single-source-of-artifact)

**Question.** My document builds two ways — *warm* (runs the analysis) and *cold/static* (renders
committed artifacts, no data). How do I keep the two modes from silently producing different output?

**Status.** Promoted from the *black_education* deployment (2026-07-30).

## The invariant

**One production per artifact, consumed identically in every build mode.** Each table, figure, or number
is *produced once*; every build mode — warm, cold, Overleaf — consumes that same production. The failure
is producing the "same" artifact twice, by two code paths that are *assumed* to match and don't.

This is the **artifact-level face of PLP's single-source-of-truth**. For a number it is the manifest
handle (`handle → value`: one recorded value, shown everywhere). For a table or figure it is *one
rendering, saved-and-shown*: the file you `\input` / `\includegraphics` is the file you produced.

## The trap it prevents (a real one)

A chunk hook wrote a cleaned, `kframe`-stripped table to `tables/<label>.tex` for the cold `\input` path,
but returned knitr's **raw framed** output inline for the warm path:

```r
writeLines(clean, tf); return(x)   # WRONG: the file gets `clean`, the inline path gets raw `x`
```

knitr emits an orphaned `\end{kframe}` for `results='asis'` tables, so the *warm* xelatex compile broke
for **every table** — unseen for **8 days**, because the team only ever built cold. Two productions
(`clean` to file, `x` inline) assumed identical, and weren't.

**Fix — produce once, consume identically.** Minimal: `return(clean)` (both paths get the stripped
version). Purer: have the warm path `\input` the very file it just wrote, so warm ≡ cold *by
construction*.

## Rules that fall out

1. **Produce once.** If an artifact is written to a file *and* shown inline, both must be the *same*
   production — ideally the display path consumes the file rather than a parallel render.
2. **CI-test the mode you don't ship.** The broken mode is invisible until an unrelated edit exercises it.
   A warm smoke test (`Rscript knit_verify.R`) catches what a cold-only build never will.
3. **Intercepting an engine's output means inheriting its invariants.** When you replace knitr's default
   output hook, you take on the framing it silently upheld (here, the balanced `\begin`/`\end{kframe}`).

## Instances

- **Numbers** → the manifest (`pin_record()` writes the value you also display).
- **Tables** → [externalizing-tables.md](externalizing-tables.md) (self-externalizing wrappers).
- **Figures** already obey this (`ggsave` a file, then `\includegraphics` it) — which is *why* figures
  never drifted while tables did.
- **Data caches / fitted models** → the cached artifact is the single source the pipeline reads back;
  don't recompute a parallel copy for display.

## Provenance

Migrated from: black_education @ `0326a88` (fix), `d922f22` (refactor). Write-up in the paper repo:
`notes/static_build_worked_example.md` (postscript + silent-substitution tax #9). First promoted:
2026-07-30. The principle is fully general; the `\end{kframe}` orphan is knitr-LaTeX-specific.
