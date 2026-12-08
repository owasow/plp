# The CLAUDE.md install block

Paste the block below into an adopting project's `CLAUDE.md`. This is the
`library(plp)` move: it gives every AI session in that project a pointer to the
living reference, the vendoring rule, and the lesson-capture duty.

---

```markdown
## PLP (Pragmatic Literate Programming)

This project uses PLP — every reported number computed and cited (a pin bound
to a versioned source). The living reference is the kit, repo
https://github.com/owasow/plp (site: https://citeyournumbers.org). Keep a local
clone at [PATH TO YOUR CLONE OF owasow/plp] and read from it.

- Before improvising any PLP mechanics (pins, manifests, building on Overleaf without the data,
  Overleaf formatting, externalizing tables), read the relevant recipe in the kit's
  `docs/recipes/` — most questions are already answered there.
- Kit artifacts in this project (`plp.sty`, setup chunks, `pin_record.R`) are
  VENDORED copies; `notes/plp_vendored.md` records the kit commit they came
  from. Never make the build read the kit path live; re-vendor deliberately
  and update the recorded hash.
- When a PLP lesson is learned here — a workaround, a failure, a refinement —
  record it in `notes/plp_lessons.md` with enough context to generalize, and
  flag it for migration to the kit. A lesson that lives only in this project's
  notes will drift out of sync with the others.
```

---

On install, also create the two files the block names:

- `notes/plp_vendored.md` — one line per vendored artifact: path, kit commit
  hash, date.
- `notes/plp_lessons.md` — empty but for a header; the capture target the hub's
  periodic lesson sweep reads.

*Provenance: hub project, 2026-08-20 — distilled from the black_education and
emotions-paper deployments' propagation friction (each making headway the other
couldn't see).*
