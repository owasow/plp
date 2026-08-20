# PLP prompts

Paste-ready session prompts for AI-assisted work in adopting projects — the
kit's third surface, alongside the code (`../latex/`, `../scripts/`,
`../chunks/`) and the doctrine (`../docs/recipes/`).

A prompt here is **thin by design**: it states the task, the constraints, and
the acceptance gate, and it points at recipes rather than duplicating them —
the recipe is the single source of truth; the prompt is its applicator. Like
recipes, prompts are *earned*: each one was used in a real deployment before it
was admitted here, and carries a provenance line saying where.

## Using a prompt

Open a session in the adopting project, paste the prompt, adjust the bracketed
slots (file names, paths) if any. Prompts assume the session can read the kit
folder for reference; they never make the project's *build* depend on it
(see the vendoring convention in `../docs/recipes/README.md`).

## Prompts

| prompt | task | provenance |
|---|---|---|
| [claude_md_block.md](claude_md_block.md) | Install PLP's AI surface into an adopting project's CLAUDE.md — the `library(plp)` move | hub, 2026-08-20 |
| [minimal-visual-chunks.md](minimal-visual-chunks.md) | Move-only refactor: shrink an `.Rnw`'s visible code to two-line stubs, output-identity gated | emotions-paper, 2026-08-20 |

## Candidates (not yet written — awaiting a deployment to earn them)

- **Retrofit an existing manuscript** — find the hand-typed numbers, pin them
  (pairs with the recipe candidate of the same name).
- **Adopt PLP from zero** — wire the Quickstart into a project that has never
  used it.
- **The lesson sweep** — run from the hub: read `notes/plp_lessons.md` across
  adopting projects, diff against the recipes, propose migrations.
