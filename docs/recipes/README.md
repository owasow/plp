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
| [hardcode-provenance-comment.md](hardcode-provenance-comment.md) | What should travel with a hand-kept `\hardcode` literal so it can be re-derived? | promoted (black_education) |
| [eval-gating-on-overleaf.md](eval-gating-on-overleaf.md) | How do I make one `.Rnw` build both locally and on Overleaf (data absent) --- and why a whitelist hook, not a global `eval` default? | promoted (black_education) |

*(These three came in together from one project pass — the tables mechanism, the invariant it depends on,
and the naming scheme that carries its provenance.)*

## Conventions for adopting projects (drafted 2026-08-20)

Two conventions keep distinct efforts from drifting, and one ritual moves the
lessons uphill:

- **Vendoring.** Build artifacts (`plp.sty`, setup chunks, `pin_record.R`) are
  *copied into* each adopting project, never live-referenced from the kit path
  at build time — a replication package must be self-contained (the kit's own
  durability argument). Each project's `notes/plp_vendored.md` records the kit
  commit hash per artifact, so "which kit did this paper use?" is answerable
  and re-vendoring is a deliberate, diffable act. The kit path is for
  *guidance* reads only (recipes, prompts).
- **Capture.** Each adopting project keeps `notes/plp_lessons.md` — the target
  for any PLP lesson learned there (workaround, failure, refinement), written
  with enough context to generalize. The enforcement principle is the one at
  the top of this file: a lesson that lives only in one project's notes will
  drift out of sync with the others.
  *Legacy note (2026-08-28):* projects adopted before 2026-08-20 also carry a
  `notes/plp_contributions.md` from the earlier convention. That file is now the
  **ledger of already-migrated lessons** — keep it for its provenance, write no
  new captures into it.
- **The lesson sweep (hub ritual).** Periodically — end of a sprint, or when
  the hub notices headway elsewhere — a session in the hub project reads
  `notes/plp_lessons.md` (and PLP-tagged DECISIONS entries) across adopting
  projects, diffs them against these recipes, and proposes migrations. The hub
  plays the integrator role: adopting projects keep their autonomy and their
  idiom; the merge judgment happens in one place, here. The sweep enumerates
  projects with

  ```sh
  find ~/Dropbox -name plp_lessons.md -o -name plp_contributions.md
  ```

  — **both** names, so legacy outboxes and any project installed before the
  rename stay visible. A project can also deploy PLP before it is installed
  under these conventions (`performing_race` did, 2026-08-28), in which case its
  lessons sit in an ordinary project note and the glob misses them; when the
  sweep learns of such a project, install it first, then sweep.

The AI surface installs via `../../prompts/claude_md_block.md` — the block an
adopting project pastes into its CLAUDE.md, which is what makes the capture
duty and the vendoring rule visible to every future session in that project.

## Candidate recipes (not yet written)

- **Retrofitting an existing manuscript** — finding the hand-typed numbers to pin.
- **The round-trip drift check** — the build flags a pinned value that no longer matches its source.
- **Figures** — largely covered by single-source-of-artifact; a short figure-specific recipe if it earns one.
