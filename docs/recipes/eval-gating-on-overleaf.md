# Building on Overleaf without the data --- which chunks to switch off, and how `pin()` carries the rest

**Question it answers:** my canonical `.Rnw` runs the full analysis locally, but my
coauthors compile it on Overleaf, where the data and the heavy packages are absent. How do
I make one document build both ways --- analysis live locally, a faithful PDF on Overleaf ---
without maintaining two files?

## The principle

A literate manuscript has two build paths:

- **WARM** (data present, local): every chunk runs; models fit, figures render and save,
  tables write their `.tex`, the pin manifest refreshes.
- **COLD** (data absent --- Overleaf, arXiv, a coauthor's laptop): the data-dependent chunks
  must **skip**, and the document is carried entirely by **committed artifacts** (`\input`
  figures and tables) and **pinned values** resolved from a committed manifest.

Gating is the switch between them: a one-line data-presence test flips the whole document.
The code half is `chunks/01-eval-gate.Rnw` (the gate) and `chunks/02-provenance-load.Rnw`
(defines `pin()`); this recipe is the doctrine.

## What to gate, and what to keep

Cold, **skip every data-dependent chunk** --- the regressions, the plots, the SEM fits. They
have no data to run on, and their outputs are already committed. **Keep a small whitelist**
(`.cold_keep`) of chunks that must run regardless of data:

- the **manifest-load** chunk that defines `pin()` (so pinned values resolve cold);
- **build-config / toggle** chunks (rebuild flags, dataset selectors) other chunks read;
- **macro / asset** chunks --- R or LaTeX helper definitions, embedding of *committed*
  (non-data) images.

Never whitelist an analysis chunk: cold, it would run against absent data and error. The
whitelist is the setup/asset layer; the gate is for the analysis layer.

**Labels are free here.** The whitelist entries are chunk labels, and these setup/asset
chunks emit no `\label` and no `figure/<label>` file --- so their labels never reach LaTeX.
Unlike a *figure or table* chunk, whose label becomes a `\ref` key and an `\includegraphics`
filename (where an underscore is the classic `Missing $ inserted` trap), a setup chunk's
label can be named however you like. Hyphenate the labels that become floats; leave the
internal ones free. (That trap follows the *filename*, so a committed asset --- an embedded
photo, say --- wants the same underscore-free care even when the chunk label is moot.)

## Why a whitelist hook, not a global `eval` default

The obvious gate --- `opts_chunk[["set"]](eval = data_present)` --- is **silently
defeatable.** knitr resolves each chunk's options in three ordered stages:

1. **global defaults** (`opts_chunk`)
2. **local header options** (`<<foo, eval=TRUE>>=`), merged *over* the globals --- **local
   beats global**
3. **`opts_hooks`**, run *after* that merge, handed the merged options and free to rewrite
   them --- **last word**

A global `eval = FALSE` sits at stage 1; a chunk's own `eval=TRUE` sits at stage 2 and wins
the merge. One stray `eval=TRUE` and heavy code runs on Overleaf --- there is no stage
between them to undo it. Register instead an `opts_hooks` on `label`, which lives at stage 3:

    opts_hooks[["set"]](label = function(options) {
      options[["eval"]] <- options[["label"]] %in% .cold_keep
      options
    })

It fires for **every** chunk (every chunk has a `label`; knitr auto-names the unlabeled),
and because it runs *after* the merge it **overwrites** even an explicit `eval=TRUE`. The
whitelist, not the chunk's own flag, has the last word.

This is what `opts_hooks` is *for*. The feature exists to enforce cross-cutting option policy
an individual chunk can't anticipate (the canonical use: derive `fig.height` from a set
`fig.width`); a policy layer that chunks could override would enforce nothing, so
**what matters is that the hook has the last word.** The hook also **sees each chunk's `label`**,
which a global default cannot --- so it makes a *per-chunk* decision, not a uniform stamp.
Precedence and per-chunk visibility are both required for a whitelist that overrides local
flags, and only the hook has both.

(Avoid a literal dollar sign in this Overleaf-resident code --- `[["set"]]`, not the dollar
operator; see [coauthor-surface.md](coauthor-surface.md).)

## How `pin()` carries the cold document

With the analysis off, every reported number must already live in a committed manifest.
`chunks/02-provenance-load.Rnw` reads `pin_provenance.csv` and defines `pin()` in **base R**,
so it runs on Overleaf with no installs --- and it is whitelisted in `.cold_keep`, so the gate
keeps it on. In prose:

- `\Sexpr{pin("handle")}` --- warm accessor, resolves from the manifest on both paths;
- `\pin{-0.033}{handle}` --- a literal in the text (pure LaTeX, submission-safe), value visible;
- committed figures and tables are `\input` / `\includegraphics` from disk (see
  [single-source-of-artifact.md](single-source-of-artifact.md)).

So the cold document is committed artifacts + a base-R manifest reader + pinned literals ---
no data, no models, no heavy packages, and byte-for-byte the numbers of the warm build.

## Adopting --- and the conversion caveat

Starting from the kit, set `.cold_keep` to name your manifest-load and setup/asset chunks.
**Converting an existing document** is where the sharp edge is: because the hook overrides a
chunk's own `eval=TRUE`, every chunk that previously opted *itself* into running cold via
`eval=TRUE` must now be **moved into `.cold_keep`**. Miss one and it skips silently on the
cold path --- an undefined macro or a missing figure that surfaces only on Overleaf, the mode
you don't watch. After adopting, **force one cold knit** (point the data-presence test at a
missing file) and confirm nothing you needed went dark.

---

*Provenance: the first adopting project --- the `opts_hooks`-on-label whitelist that overrides
explicit `eval=TRUE` (`chunks/01-eval-gate.Rnw`, commits `93677f6`, `e89b923`) and the
warm/cold two-path build it gates. Migrated 2026-08-20.*
