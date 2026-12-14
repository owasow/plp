# PLP prompts

Paste-ready session prompts for AI-assisted work in adopting projects — the
kit's third surface, alongside the code (`../latex/`, `../scripts/`,
`../chunks/`) and the doctrine (`../docs/recipes/`).

Each prompt is short: it states the task, the constraints, and
the acceptance gate, and it points at recipes rather than duplicating them —
the recipe is the single source of truth; the prompt is its applicator. Like
recipes, each prompt was used in a real project before it was added here, and carries a provenance line saying where.

## Using a prompt

Open a session in the adopting project, paste the prompt, adjust the bracketed
slots (file names, paths) if any. Prompts assume the session can read the kit
folder for reference; they never make the project's *build* depend on it
(see the vendoring convention in `../docs/recipes/README.md`).

## Prompts

| prompt | task | provenance |
|---|---|---|
| [../START.md](../START.md) | One-prompt start: the file an assistant reads from `https://citeyournumbers.org/START.md`; branches by situation (agent in a project, chat with a pasted draft, question) and runs the first check read-only | hub, 2026-12-12 |
| [claude_md_block.md](claude_md_block.md) | Install PLP's AI surface into an adopting project's CLAUDE.md — the `library(plp)` move | hub, 2026-08-20 |
| [minimal-visual-chunks.md](minimal-visual-chunks.md) | Move-only refactor: shrink an `.Rnw`'s visible code to two-line stubs, output-identity gated | second adopting project, 2026-08-20 |

## Candidates (not yet written — awaiting a deployment to earn them)

- **Retrofit an existing manuscript** — find the hand-typed numbers, pin them
  (pairs with the recipe candidate of the same name).
- **Adopt PLP from zero** — wire the Quickstart into a project that has never
  used it.
- **The lesson sweep** — run from the hub: read `notes/plp_lessons.md` across
  adopting projects, diff against the recipes, propose migrations.
