# Roadmap

What the kit does not do yet, and what we intend to add. Items come from lessons recorded in
adopting projects and swept back here, and from people outside those projects who tried the kit; the detailed candidates, with their origin entries, are in
the [recipe index](docs/recipes/README.md#candidate-recipes-not-yet-written). Order is rough
priority. Nothing here is promised for a date.

## A self-audit you can run before any setup

**The gap.** The [pre-submission checklist](docs/pre-submission-checklist.qmd) lists ten checks
drawn from an audit of 200 published articles, but you run them by hand. The audit itself was
run by an AI assistant following a written rubric, with a second pass that tried to refute each
flag. That instrument is not in the kit. An author who wants to know "does my paper have one of
these?" has to do the reading or improvise a prompt.

**Why it comes first.** The first outside person to try the kit works only in Overleaf and ran
the checker on a paper with no pins. All it could report was a count of unpinned numbers, which
is a cost with nothing to show for it. A check that returns findings in a few minutes, with no
setup, is the better place to start. Pinning is what a project adds when the same kind of flag
keeps coming back, or when the paper will go through many revisions, has coauthors, or depends
on saved results.

**What to add.**

- *A self-audit prompt.* Point an assistant at your manuscript and supplement. It lists each
  sentence that disagrees with your own tables, with the quote, the table entry, and the kind of
  mismatch (significance, magnitude, sign, sample size, rounding).
- *A second pass that argues the other side.* For each flag, the best case that the sentence
  is fine: a rounding convention, a named alternative model, an omitted category. In the audit
  about three in ten substantive flags were refuted this way, and significance flags were the
  least reliable, so the prompt says so up front.
- *A short guide to reading the output.* What counts as a real mismatch, what to do with a
  flag you cannot settle, and which kinds of flag a pin would prevent from recurring.

**Limits to state with it.** A sweep checks the paper once, on the day you run it. It compares
the text with tables in the same document, so if both came from an older run they agree and the
sweep passes. Its flags need a person to confirm them. It is meant for checking your own paper
before submission.

## Figures: keyed labels, and figures that must agree with their tables

**The gap.** Pins and the manifest cover numbers in prose. A figure is also a rendered artifact
full of numbers, and its labels are hand-typed text sitting beside generated values, the same
way a prose number sits beside its table. Today the kit says nothing about them.

**The specimen.** A 2026 paper whose public archive we reran: the plotting code builds one list
of models and a separate vector of axis labels, and matches them by position. Two were out of
order, so the figure attributes 0.40 to one outcome and 0.24 to another while the text and the
table, built from a *named* list in the same script, have them the right way round. In the same
figure a helper looked up the cluster variable in the model frame, found nothing, and silently
fell back to unclustered errors; one interval that spans zero in the table does not in the figure.
Both errors reproduce perfectly from the archive. A cold rebuild redraws them. A prose pin
cannot see them.

**What to add.**

- *Labels from the key.* A recipe and a small helper: derive every axis or facet label from the
  model's outcome name through a lookup table, never from a parallel vector. The label is the
  handle; a label with no key is an unsupported number.
- *Figure-table agreement check.* Draw figure and table from one stored estimates object, or
  assert by outcome name that the estimates and intervals the figure plots equal the table's.
  One `stopifnot` catches both errors above.
- *Cluster-variable guard.* A one-line assertion that the clustering variable resolved to a
  vector of the right length. `vcovCL(cluster = NULL)` is a silent downgrade.
- *Doctrine.* "Captions, notes, row and column labels are prose inside a float" already appears
  in the paper's notes. This extends it to axis labels and names the mechanism: a join by position.

## Cached results that cannot lie

`cached(name, inputs, {code})`: every saved result carries a fingerprint of its inputs and of the
code that made it; a read is fresh, stale (stop or rebuild) or missing (rebuild). A
`source_fingerprint` column in the manifest lets the checker say "pin resolves, source artifact
stale." Motivated by a specification-curve file that stayed stale for three days at zero drift.
Waits on first use in the origin project.

## The rewrite phase: repin and pin_diff

Port `repin` (rewrite drifted literals from the manifest, keeping decimals and separators,
listing sign flips) and `pin_diff` (compare two versions of the source: dropped pins, reworded
claims, hand-edited literals). Tools exist in the origin project as `pin_relock_csv.py` and
`pin_diff.py`.

## The clean build as audit

Four tests and when to run them: cold knit; rebuild from raw with a column-level diff against a
backup; the set of `\includegraphics` targets identical cold and warm; manifest non-empty at the
end. A recipe, plus a checklist entry.

## Safe partial pipeline reruns

Back up, rerun, column-diff. No environment-variable default that differs from the project's
primary configuration. Stamp the configuration on the artifact and assert it at knit time.

## Checker and recorder hardening

Validate the manifest on every read; follow `\input{}` for pins and citations; scan live text
only; normalize manifest values as prose literals are normalized; replace rows by producer;
warn when a producing script changed after its rows were recorded; strict mode in `plp.sty`
(`\DeclarePin`, render only declared handles).

## Pin the number, assert the map

A pin certifies that a number came from the code at a version, not that the code encodes the
world. Recodes, value labels and crosswalks need their own assertions: the map against a copy of
the codebook, disjointness, and a marginal check against a known frequency. The figure item
above is the same lesson one layer down: a join that nothing checks.

## Smaller items

- A second document in one repo (prefixed handles, build takes the document name).
- Derived-artifact provenance: talks, posters and blurbs name the handles they copied.
- A Claude Code skill wrapping [START.md](START.md).
- Zenodo DOI and a chosen license on the first tagged release after v0.3.

## How items get here

A lesson is recorded in an adopting project's `notes/plp_lessons.md`, swept into the recipe
index's candidate list, and promoted here when it has a specimen or a second project confirming
it. Fixes and new specimens are welcome as issues on
[GitHub](https://github.com/owasow/plp/issues).
