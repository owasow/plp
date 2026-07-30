# Recipe: name externalized artifacts by their chunk label (derived names as join-keys)

**Question.** If I externalize a table to `tables/<chunk-label>.tex` — deriving the filename from the
knitr chunk label instead of typing an explicit `out = "foo.tex"` — am I losing provenance? Is a derived
name "magic" that hides where the artifact came from?

**Status.** Promoted from the *black_education* deployment (2026-07-30).

## The answer: a derived name is a join-key, not magic

The chunk **label** is a *join key* that threads three things onto one identity:

```
code (the chunk)  ↔  artifact (tables/<label>.tex)  ↔  cross-reference (\label{tab:<label>})
```

That is the **same key-based chain of custody PLP uses for numbers** (`handle ↔ value ↔ script`), lifted
one level up and pointed at a file. Because the filename is *derived* from the chunk, the key **cannot
drift** from the code that produced it. An explicit hand-typed out-path is more *visible* at the call
site, but it can typo or fall out of sync — the derived key cannot. So convention-over-configuration
naming here is not hidden magic; it is **provenance by construction.**

## Gotchas

- **It's a *thin* key.** It carries identity only — no `value` / `script_version` / `source` payload the
  way a manifest row does. For full provenance you still want a `% HARDCODE`-style marker and `git log`.
  The join-key tells you *which code made this file*, not *from what data, at what version*.
- **It holds only while the three stay aligned:** `chunk label == file stem == \label suffix`. A chunk
  rename becomes a **three-place edit** (or a broken link). Keep them locked together.

## Generalizes to

Any convention-over-configuration artifact naming — figures (`figures/<label>.pdf`) as much as tables. It
unifies numbers, figures, and tables under **one keying scheme**: an identity that ties display, artifact,
and source together by a name you don't maintain by hand. Pairs with
[single-source-of-artifact.md](single-source-of-artifact.md) (produce once) and
[externalizing-tables.md](externalizing-tables.md) (the mechanism that uses the label to self-name).

## Provenance

Migrated from: black_education @ `23ac859` — project guide `notes/table_style_guide.md` §0. First
promoted: 2026-07-30. Fully general.
