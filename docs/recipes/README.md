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
| [Externalizing tables](externalizing-tables.md) | How do I externalize every table to a committed `.tex`, DRY-ly, for a warm/cold dual-mode build? | promoted |
| [One source per artifact](single-source-of-artifact.md) | How do I keep a warm/cold dual-mode build from silently drifting? | promoted |
| [Chunk labels as file names](derived-names-as-join-keys.md) | If I name an externalized artifact by its chunk label, am I losing provenance? | promoted |
| [Formatting for coauthors in Overleaf Visual mode](coauthor-surface.md) | How do I format the canonical `.Rnw` so coauthors in Overleaf Visual mode see prose, not code? | promoted (emotions-paper) |
| [Notes that travel with hand-kept numbers](hardcode-provenance-comment.md) | What should travel with a hand-kept `\hardcode` literal so it can be re-derived? | promoted |
| [Building on Overleaf without the data](eval-gating-on-overleaf.md) | How do I make one `.Rnw` build both locally and on Overleaf (data absent) --- and why a whitelist hook, not a global `eval` default? | promoted |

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
- **Figures: labels from the key, and figure-table agreement** — derive axis and facet labels from the
  model's outcome name through a lookup, never from a parallel vector matched by position; draw figure
  and table from one estimates object, or assert by outcome name that plotted estimates and intervals
  equal the table's; assert the cluster variable resolved. Specimen (2026-12-14): a published figure with
  two labels swapped and unclustered error bars, reproduced exactly from the archive. Text and table were
  right. See [ROADMAP](../../ROADMAP.md).

Added by the 2026-12-10 sweep of black_education (triage and provenance in the hub's
`notes/lesson_sweep_2026-12-10.md`; origin entries dated in that project's `notes/plp_lessons.md`):

- **Cached results that cannot lie** — `cached(name, inputs, {code})`: every saved result carries a
  fingerprint of its inputs and producing code; reads are fresh / stale (fail loudly or rebuild) /
  missing (rebuild); a `source_fingerprint` manifest column lets the check say "pin resolves, source
  artifact stale"; frozen constants proven bit-exact (`sprintf("%a")`). Doctrine already in the
  Resources overview and `rds_cache_heavy_chunks.txt`. Gated on first use in black_education.
- **The clean build as audit** — four tests and when to run them: cold knit; from-raw rebuild with a
  column-level diff against the backup; the set of `\includegraphics` targets identical cold and warm;
  manifest non-empty at the end. Stochastic data-prep steps removed or reported with their spread.
- **The rewrite phase** — repin keeps each literal's decimals and separators and lists sign flips, then
  the *words* around every drifted handle are read before trusting the build ("SD", "threefold", units);
  `pin_diff` between two source versions reports dropped pins, reworded claims, hand-edited literals;
  a claim's `note` is the exact sentence it licenses. Tools exist in black_education
  (`pin_relock_csv.py`, `pin_diff.py`); port as `scripts/repin.py` and `scripts/pin_diff.py`.
- **Safe partial pipeline reruns** — back up, rerun, column-diff ("only the columns I meant to change
  changed"); no env-var default that differs from the project's primary configuration; stamp the
  configuration on the artifact and assert it at knit; set the chunk cache aside after any input change.
- **Checker and recorder changes, not recipes** (for a kit code session): validate the manifest on every
  read and refuse a damaged file; follow `\input{}` / `\@@input` for pins and citations, and refuse to
  prune while any cited-file scan is incomplete; run the mismatch scan on live text only (skip `% OLD`
  lines and `\iffalse…\fi`); resolve text-valued claim handles instead of reporting them unresolved;
  `--prune` under the lock with temp-then-rename; warn when a producing script changed after its rows
  were recorded; replace manifest rows by producer (lazy, atomic at end of run, duplicate keys an error).

Added by the same sweep from the emotions paper (`UCHV .../notes/plp_lessons.md`, open lessons and
entries of 2026-10-23 and 2026-11-06). Three corroborate the black_education items above and are
folded into them: a frame cache named by a key from its inputs plus a results file the document loads
under a fast flag, with a visible "Full render / Fast render: loaded from results computed <time>
(inputs <key>, commit <sha>)" line (→ cached results); `pin_inject.R` as a repin tool, with the
no-nested-pins rule and skipping the second knit when the injector changed nothing (→ the rewrite
phase); a `script` argument that must be a LITERAL path, since a session global re-acquires the
wrong file at knit time (→ checker lint: a row's producer must contain a pin call for its handle).
New candidates:

- **A second document in one repo** — one manifest with prefixed handles; the build takes the document
  name; table writers parameterized by destination; source another document's pipeline only under a
  no-emit guard; captions in a shared file are position-neutral (`\ref`, never "in the appendix").
- **Two-check release** — before results leave the project, a blind re-implementation from the data
  and a written design only, and an adversarial review of the code briefed to assume it wrong. The
  replication cannot see a wrong summary of right numbers; the review cannot establish that the
  numbers are right.
- **Rerun on an alternative frame** — evaluate the unchanged chunks in a seeded environment holding
  the alternative data; guard self-loading lines; mask frame-size anchors for the alternative pass;
  one set of model definitions yields the two-column comparison.
- **Strict mode for `plp.sty`** — `\DeclarePin{handle}` per manifest row and a mode in which `\pin`
  renders only a declared handle; the kit's LAX/STRICT distinction exists in prose, not in macros.
- **Gotchas for [externalizing tables](externalizing-tables.md)**, ready to add: a GENERATED banner on
  every emitted `.tex` (Overleaf's SyncTeX drops a coauthor inside the artifact); a kable table is
  already a float, never wrap its `\input` in `{table}`; every `kbl()` writing a shared table passes
  `label=` explicitly; a `\pin` in a captions file is never repinned, so captions that quote numbers
  are templates filled at table-write time; p-value pins carry their operator (`\pin{= .017}{key}`).

Added by the same sweep from performing_race (`notes/plp_lessons.md`, F1a–F10; a hand-edited `.tex`
with no knit step, half of whose reported numbers are other people's):

- **Pin the number, assert the map** — a pin certifies that a number came from the code at a version; it
  certifies nothing about whether the code encodes the world. A hardcoded code→category map that was
  wrong from code 10 up passed every check (0 mismatched, stable build, output-neutral) and put two
  wrong figures into a paper under review. Recodes, value labels and crosswalks need three assertions:
  the map against a literal copy of the codebook; disjointness between categories; a marginal sanity
  check tied to a known external frequency, which fires loudest. A `factor()` naming fewer levels than
  the source is a silent recode.
- **Retrofitting an existing manuscript** (listed above; now has its gates) — a retrofit that touches
  the `.tex` is output-neutral: `pdftotext` before and after, diff empty. A generator-only change takes
  the cheaper gate: manifest values byte-identical and the check still clean. Name which gate a change
  needs. The manifest is not automatically the authority: investigate a disagreement in both
  directions before either side moves.
- **Derived-artifact provenance** — a talk, poster, grant summary or press blurb is a hand-kept copy of
  pinned numbers outside the build. Each quoting unit names the handles it copied
  (`<!-- pins: card_n_origins=29 -->`), one README line records the manuscript commit the numbers
  came from, and verification is a grep against the manifest. Twin of hardcode-provenance-comment.
- **Spec and code items** — a share or gap handle derives its own denominator into the note, never
  typed (two universes, 21% vs 20%, surfaced on first use); `check_pins.py` should normalize manifest
  values as it normalizes prose literals (`2,159` in the manifest made three pins unresolved);
  `script_version` needs a prefix (`git:` / `sha256:`) and a hash fallback when the root is not a
  repo; and a decision on `generated` stamping: two deployments need value-conditional stamps for the
  stable-build gate, while the retired-row report depends on unconditional ones (two columns, or
  producer-replace, resolves it). What "identical" means per format for a clean-build comparison:
  `.tex` bytes, PDF text, PNG bytes (a PDF carries a creation date).
