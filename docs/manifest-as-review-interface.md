# The manifest as a review interface

**Status.** Draft argument, not a recipe. Written 2026-08-07, revised 2026-12-07. No referee or
replicator has yet used a shipped manifest this way; the case below is why they could.

> Every other document in this kit is written from the author's seat: bind your numbers so
> **you** don't drift. This one is written from the reader's seat. The claim is that
> `pin_provenance.csv`, shipped alongside a paper, is not only an authoring discipline — it is
> the first verification affordance a referee, editor, or replicator has ever been given for
> prose.
>
> Companion to `claim-manifest-spec.md` (the format) and `provenance-file-spec.md` (the file).
> Nothing here requires a format change.

## The asymmetry that motivates this

Authoring tooling scaled. `\ref`, `\label`, `\Sexpr`, knitr, Quarto, Overleaf — thirty years of
steady improvement in binding a document's numbers and pointers to what generated them.

Consumption tooling did not scale at all. A referee in 2026 reads a PDF, exactly as in 1996,
except the PDF now carries ~90 numbers in prose and a 40-page appendix. **There is no `\ref`
for the reader.** There is no way to ask a paper "where did this number come from" and get an
answer, and no way to ask "which of these numbers is even checkable."

So the gap between what can be produced and what can be checked has widened monotonically —
and it widened *because* the authoring side improved. This is not a story about careless
authors. It is a story about an artifact outgrowing its verification method.

## What the audit shows about the reader's position

Study A audited 200 APSR/AJPS articles (2015–2024, 100 per journal, 20 per year), comparing
every in-text number against the tables of the same paper.

| | n=200 |
|---|---|
| Numbers in prose per paper | mean **92**, median 83, max 435 |
| Papers with >100 prose numbers | 66 / 200 |
| Prose numbers with **any** table referent | **39%** (7,082 / 18,313) |
| Papers with ≥1 candidate discrepancy | **90%** |
| Papers with ≥1 substantive candidate | **66%** |
| Flags whose prose and referent sit on **opposite sides of the main↔SI split** | **42%** |
| Trend in numbers per paper, 2015→2024 | **none** (+0.24/yr, SE 1.21) |

Four readings matter for this document.

1. **61% of numbers in prose have no table counterpart anywhere.** They are not wrong; they are
   *unfalsifiable*. No referee, replicator, or co-author can check them even in principle. This
   is the reader's actual situation, and no existing artifact discloses it.
2. **The burden is not growing — it is already past the limit, and has been for a decade.** The
   argument does not need a trend, which makes it robust to a larger sample finding a flat line.
3. **The load is wildly unequal and entirely unmeasured.** IQR of 60–126 numbers, max 435.
   A referee handed the outlier has a categorically different job from one handed a short
   paper, and nothing in the assignment, the deadline, or the report template acknowledges it.
4. **This is not a replication-failure story.** Recent work finds published tables reproduce at
   high rates. *[Verify the citation and figure before use — ReproAI / Xu & Yang 2026.]* The
   tables are fine. The **sentences about** the tables are what nothing checks.

## The three queries a shipped manifest answers

A manifest is not a certificate. It is a **queryable surface**, and its value is that these
questions become mechanical rather than rhetorical.

### 1. Composition — "how much of this paper is even checkable?"

`claim-manifest-spec.md` already specifies the report:

```
47 reported numbers        12 claims
  19 live                     8 bound and holding
  12 pinned                   1 bound and FAILING
   6 derived, verified        2 bound, operands unresolved
   4 declared hardcodes       1 proposed by lint, not adopted
   3 undeclared literals
```

Read from the author's seat that is a progress bar. **Read from the reader's seat it is a
disclosure statistic** — the paper-level analogue of the audit's 39%. It says: of the numeric
assertions in this manuscript, here is how many are bound to computation, how many are
deliberate constants with stated reasons, and how many are bare literals nobody can check.

The four-state continuum (LIVE / PIN / HARDCODE / LEAVE) was designed as an author's ladder.
It doubles as a **reader's confidence grading**, at no additional cost.

### 2. Provenance — "what produced this number?"

Every row already carries `script`, `script_version`, `source`, `generated`. A reader who
wants to know where `-0.033` came from gets a file path, a git SHA, a dataset, and a
timestamp — without running anything, without the data, and without the author's help.

This is what makes the manifest degrade well: **a manifest keeps working after links break.**
Five years on, when the archive is gone and
the cluster is decommissioned, the manifest still records what was computed, by which script
version, and what the answer was. Compare the four funded UK research databases that have
simply gone dark.

### 3. Blast radius — "which sentences depend on this?"

The `operands` column exists so a checker can answer *"which claims depend on this number?"*
without parsing expressions. The spec motivates this as an author's query during revision.

It is at least as useful to a **referee asking for a robustness check**. Today, "please re-run
with clustered SEs" is a request whose textual consequences neither party can enumerate — the
author re-runs, updates what they notice, and the referee cannot tell what was missed. With
registered operands, the same request returns a list of every sentence at risk, *by prose*.
That converts an unbounded revision into a bounded one, which is a service to both sides.

## The main-text / SI case — restated after a correction

**42% of the corpus's flags have their prose in the main text and their referent in the SI, or
the reverse** — against 40% main-only and 18% SI-only.

> **★ Corrected 2026-08-07.** An earlier version of this section claimed the split defeats
> `\ref`, and that authors therefore hand-type every main→SI pointer. Omar: *"not likely that
> Latex can't reach — I'm guessing split btwn main and Appendix is done after compiling single
> doc in most cases."* Right, and the claim assumed separately compiled documents, which was
> never established. Two further honesty points: the 42% is a share of **flags**, not a rate —
> the rubric does not record whether a checkable number sits in the main text or the SI, so no
> denominator exists and "concentrated" is unsupported. High exposure alone would produce it.

What survives is narrower and does not depend on compilation topology:

- **`\ref` binds a pointer to a label, not to content.** It renders whatever label was typed,
  cleanly and without warning. Aim it at the wrong label and you get a confident pointer to the
  wrong table — which is what most of the audit's cross-reference errors look like. A footnote
  citing Table A12 for results in A13 is fully consistent with a correct `\ref`.
- **A handle binds to a value or a claim.** "Table A12 shows no significant employment effect"
  can be bound to the employment estimate, so aiming the sentence at the wrong table becomes
  detectable — the predicate fails against the number the prose actually asserts.
- **The reader's problem is untouched by either.** Whatever the author's build, the referee has
  two PDFs. A caption saying "see Table A9" strands them in the other file, and no
  cross-reference machinery follows.

So one `pin_provenance.csv` per submission is still the right rule — an SI number and a
main-text number become the same kind of object, and an SI claim can reference main-text
operands without a cross-file join. But the argument is **binding to content rather than to
labels**, not a deficiency in LaTeX.

This also supplies the missing mechanism for an earlier finding: papers audited *with* their
SI yield **2.1× more substantive flags** than the same papers audited main-text-only (paired
design). That was read as "more material, more opportunities." The
better reading is that the boundary is itself the drift surface — you find more not because
there is more text, but because you can see both sides of a join nothing else checks.

## What this asks for, concretely

Ordered by cost. The first costs nothing and is not ours to ask twice.

1. **Distribute manuscript + appendix as one navigable PDF for the review copy**, even if split
   for publication. This is a *reader-side* ask, not a fix to the author's build — most authors
   already compile the two together and split afterward, so their `\ref` pointers are fine. The
   referee is the one holding two files, where "see Table A9" is a dead end and every internal
   link stops at the document edge. One PDF makes those links live. Several journals already do
   this; it requires no new policy infrastructure.
2. **Ship `pin_provenance.csv` in the replication package.** It is a few kilobytes of CSV, it
   is a byproduct of the cold build already required, and it is the only file in the package
   that speaks about the *prose*.
3. **Report the composition statistic in the paper**, the way a power analysis or a
   pre-registration link is reported. One line: *"Of 63 reported numbers, 44 are bound to the
   analysis manifest, 6 are declared constants, 13 are unbound."* That number will be
   embarrassing at first. The number was always this bad. Reporting it makes it visible.

## Limits, stated plainly

- **A manifest does not verify the computation.** It binds prose to what the script produced;
  whether the script is right is a different study (Study B, recomputation). A paper can be
  fully pinned and entirely wrong.
- **Claims have no lexical marker**, so coverage cannot be enforced the way it can for
  numerals. A linter can propose candidates and record which the author declined — turning an
  unenforceable norm into a disclosed one, which is weaker but real.
- **Authors can lie**, or pin selectively. The manifest is a disclosure instrument, not an
  audit. Its defense is that selective pinning is visible in the composition report.
- **The composition statistic invites gaming**, and worse, the naive version *penalizes
  precision* — a paper that reports numbers specifically enough to be checkable will show more
  unbound literals than one that reports vaguely. Any journal-facing metric must normalize by
  exposure or it creates exactly the wrong incentive. (In Study A the raw per-paper rates
  differ across journals; normalized per checkable number they are 4.7 vs 4.6 substantive per
  100 — indistinguishable. The raw gap was entirely an exposure artifact.)
- **Most of this is not implemented.** `check_pins.py` checks numeric pins and inline claim pins.
  The reporting and journal-facing proposals here argue a position; they do not describe shipped behavior.

## Why this framing is worth adopting

It moves the contribution from *advice for careless authors* to *infrastructure for review*.
The first invites the reply "we already proofread." The second names a job nobody currently
does, explains why it cannot be done by reading harder, and proposes an artifact that makes it
tractable — one that falls out of a build the author is already being asked to run.

It also reframes the audit's headline. **39% checkable is not primarily an error statistic.**
It is a measure of how much of a paper is legible to a reader at all. The other 61% is where
the firehose is pointed at someone with no instrument.
