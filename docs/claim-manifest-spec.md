# Claim manifest spec (v0.2, draft) — one macro, one manifest

> **★ REVISED (Omar, 2026-08-06):** *"my (weak) instinct is everything should work with
> `\pin{claim}{some mathematical check?}`"* — **the instinct is right, and the three
> objections I raised for a separate `\claim` macro do not survive.** Revision recorded below;
> the rest of this document describes the unified design.
>
> **1. "The check differs in kind."** It does not. In both cases the check is *evaluate slot 2
> and verify it supports slot 1.* The clean dispatch is on **the return type of the
> predicate**, not on slot 1: a **numeric** result is compared to the literal; a **boolean**
> result must be `TRUE`. That is unambiguous even for awkward cases like
> `\pin{two-thirds}{= a/b > 0.6}`, where slot 1's type is unclear but slot 2's is not.
>
> **2. "Failure means something different."** Wrong, and symmetric on inspection: a *failing*
> value-pin and a *failing* claim-pin are **both errors in the paper**; an *absent* pin and an
> *absent* claim are **both undeclared**. The distinction I drew was between failing and
> absent, not between values and claims.
>
> **3. "Reporting differs."** A reporting concern, not a syntax one — the composition report
> can key on the predicate's return type.
>
> Against those, the unification arguments hold: one thing to learn, one thing to grep, and
> the **edit path** stays a single field as prose evolves from a hardcode to a value to a
> claim. That is the same argument that reinstated `~`, applied consistently.

## One manifest, one macro

`pin_provenance.csv` records every bound assertion — numeric or verbal. A claim row is just a
row whose predicate returns a boolean and whose `value` is `TRUE`/`FALSE` rather than a
number. Columns that only claims use (`threshold`, `operands`) are simply empty for numeric
rows, which the spec already does for `type` and `value_raw`.

Two files were the earlier draft; one file follows the macro. **Keep the namespace single** so
a claim's operands can reference numeric handles without a cross-file join.

## Document form

```latex
% numeric, manifest-backed        -> compare literal to `value`
The coefficient is \pin{-0.033}{acme_fear}.

% numeric, inline derivation      -> evaluate, compare to literal
The gap is \pin{0.237}{= strong_tie/weak_tie - 1}.

% verbal, inline predicate        -> evaluate, require TRUE
%   note: p_civil_m3 is a HANDLE in the manifest, not a local variable
The effect is \pin{not statistically significant}{= p_civil_m3 >= 0.05}.

% verbal, manifest-backed         -> look up, require holds = TRUE
In Sandwich and Guildford, the working class gives
\pin{more split votes}{claim_17} than the middle class.
```

**One macro, four uses, one rule:** *slot 2 must evaluate to something that supports slot 1.*
Numeric result → compare. Boolean result → must be `TRUE`.

**Prefer the manifest-backed form for real claims.** A compound predicate inlined into a
sentence destroys the prose it is meant to protect — which is why slot 2 accepts a
handle.

## ★★ Operands must be handles, not bare variables

Omar, 2026-08-06: *"simplest story is `p` is a variable but of course we won't have unique `p`
for every sentence… so this doesn't quite have provenance."*

Correct, and my examples above were the cause. **`= p < 0.05` is not a check.** `p` is a
transient local; a paper has dozens of them; nothing says which model, which coefficient,
which specification. A predicate over unbound names is a comment that looks like code.

The rule, stated properly:

> **Every operand in a predicate must be a handle in `pin_provenance.csv`.** Handles are
> globally unique and carry `script` / `script_version` / `source` / `generated`. That is what
> gives the predicate provenance — the same property `\pin{-0.033}{acme_fear}` has, and for
> the same reason.

```latex
% NOT a check -- `p` resolves to nothing
\pin{not statistically significant}{= p >= 0.05}

% a check -- every name is a manifest row with its own provenance
\pin{not statistically significant}{= p_civilrights_m3 >= 0.05}
```

### ★ The consequence: the manifest outgrows "displayed numbers"

`provenance-file-spec.md` currently says **one row per *displayed* number**. Claims break that
assumption, because a claim routinely rests on quantities the prose never prints — the p-value
behind "significant", the two subgroup means behind "larger than", the SE behind "precisely
identified."

So adopting claim pins means the manifest records **everything a claim depends on**, displayed
or not. That is a real scope expansion and the cost of this extension.

Two things make it bearable:

1. **Emit per model, not per number.** Register a whole fit in one call —
   `scripts/pin_model.R`, shipped in this kit:
   ```r
   m3 <- lm(support ~ civilrights + controls, data = d)
   pin_model(m3, model = "m3", terms = "civilrights",
             source = "data/analysis.rds", script = "code/02_models.R")
   # emits b_civilrights_m3, se_civilrights_m3, p_civilrights_m3, n_m3
   ```
   One line, four handles, each with its own script / version / source. Nobody maintains
   dozens of rows by hand. `N` is emitted unconditionally because nearly every claim about a
   model needs it and the prose almost never prints it.
2. **A naming convention does the rest.** `b_ / se_ / p_ / n_` + term + model reads
   unambiguously in a predicate and sorts usefully in the CSV.

### And it buys something back

Once p-values and SEs are handles, the `operands` column answers a question the paper cannot
currently answer at all: **"which sentences depend on this model?"** Re-run a specification,
and the checker lists every claim at risk — by prose, not by handle. That is the query that
makes the whole design worth its cost, and it only exists because the operands are registered.

## ★ Scope: pin the blast radius, not the number

Omar, 2026-08-06: *"because `\pin{}{}` has two non-executed options, there's little risk of
being overly inclusive… `\pin{the result is precisely identified (p < 0.01)}{= p < 0.01}`"*

**Both slots are inert.** `plp.sty` renders slot 1 verbatim and discards slot 2 — nothing is
evaluated at compile time, on Overleaf, or at a typesetter. So wrapping *more* prose costs
nothing at build time, and the usual agonising over "does this deserve a pin?" simply does not
arise. Be inclusive.

**And inclusiveness is not merely harmless — it is better.** Consider the two scopes when `p`
later drifts to 0.03:

| scope | what the interrupt shows you | what you'd do |
|---|---|---|
| minimal — `the result is precisely identified (\pin{p < 0.01}{= p < 0.01})` | the parenthetical | update the number, **leave "precisely identified" standing** |
| **blast radius** — `\pin{the result is precisely identified (p < 0.01)}{= p < 0.01}` | the whole clause | rewrite the clause, which is what actually broke |

The tripwire's job is to hand a human the text that needs judgment. **Pin the span that would
have to be rewritten, not the smallest span containing the number.** That span is usually a
clause, sometimes a sentence.

Note this is something `\Sexpr` structurally cannot do: it is a value substitution, so it must
be minimal. Inertness is what lets a pin wrap prose — another case where the impure construct
is the more capable one.

### The one real caution: scope and predicate must match

Wrapping wide with a narrow predicate creates **false assurance** — the pin passes while half
the claim goes unchecked:

```latex
% BAD: "robust to controls" is wrapped but never tested
\pin{precisely identified and robust to controls (p < 0.01)}{= p_main_m1 < 0.01}

% GOOD: the predicate covers everything the span asserts
\pin{precisely identified and robust to controls (p < 0.01)}{= p_main_m1 < 0.01 & p_main_m4 < 0.05}
```

So the rule has two halves: **widen the scope to the blast radius, then widen the predicate to
match it.** If a clause asserts two things, conjoin two conditions — or split it into two pins.
A checker can flag the asymmetry crudely but usefully: a multi-clause span with a
single-operand predicate is worth a warning.

## Schema

| column | required | what it is | example |
|---|---|---|---|
| `handle` | yes | unique key; the join target for `\pin{}{handle}` | `claim_17` |
| `value` | yes | for claims, `TRUE`/`FALSE`; for numbers, the display string | `TRUE` |
| `note` | yes | short human description of what is asserted | `WC split-voting exceeds MC in Sandwich` |
| `predicate` | claims | the boolean expression, over handles in this file | `split_wc_sand > split_mc_sand` |
| `operands` | claims | comma-separated handles the predicate reads | `split_wc_sand,split_mc_sand` |
| `threshold` | optional | the α, cutoff or tolerance the claim depends on, **stated** | `0.05` |
| `script` | yes | file that evaluated it | `code/04_claims.R` |
| `script_version` | yes | git short SHA at generation | `a1b2c3d` |
| `source` | yes | dataset it derives from | `data/analysis.rds` |
| `generated` | yes | ISO-8601 timestamp | `2026-08-06T14:02:00-0700` |

### Why the evaluated result is written down

A manifest that only stored the predicate would need the data to say anything. Storing the
**evaluated result** means the row is a durable record of what was checked and what the answer
was at that build — so the claim degrades gracefully when the archive does not survive.

### Why `threshold` is its own column

Because it is usually the real dispute. In our audit, roughly a third of significance flags
were refuted on the grounds that the paper used p<0.10, or a one-sided test, and **never said
so**. Forcing the threshold into a field makes the convention explicit and machine-readable —
which fixes something better than an error.

### Why `operands` is separate from `predicate`

So a checker can answer *"which claims depend on this number?"* without parsing expressions.
When a coefficient moves, you want the list of sentences at risk. That is the query the whole
design exists to serve.

## Two modes, declared by construct

| construct | mode | on a change |
|---|---|---|
| slot 2 returns a **number** | **update** | regenerate; no human needed |
| slot 2 returns a **boolean** | **interrupt** | if it flips to `FALSE`, **fail the build** and quote the sentence |

The mode is a consequence of the predicate's type, so the author picks it by writing the
check, not by remembering a second macro name.

The build failure should print the prose, not just the handle:

```
CLAIM FAILED  claim_17  (code/04_claims.R, a1b2c3d)
  predicate : split_wc_sand > split_mc_sand   -> FALSE  (0.093 vs 0.127)
  asserted  : "more split votes"
  at        : paper.Rnw:412
  This sentence needs rewriting, not re-running.
```

A rerun fixes a stale number. A stale argument needs the author.

## Reporting

`pin check` should report claims alongside numbers, as composition rather than pass/fail:

```
47 reported numbers        12 claims
  19 live                     8 bound and holding
  12 pinned                   1 bound and FAILING
   6 derived, verified        2 bound, operands unresolved
   4 declared hardcodes       1 proposed by lint, not adopted
   3 undeclared literals
```

The last claim line matters: because claims have **no lexical marker**, coverage cannot be
enforced the way it can for numerals. What a linter *can* do is propose candidates and record
which the author declined — turning an unenforceable norm into a disclosed one.

## ★ Handles bind to values; `\ref` binds to labels

Added 2026-08-07 from the Study A distribution. **Revised the same day** — the first version of
this section claimed the main/SI split defeats `\ref`. Omar: *"not likely that Latex can't
reach. I'm guessing split btwn main and Appendix is done after compiling single doc in most
cases."* Correct, and the original claim assumed a compilation topology never established.

**42% of the corpus's 770 flags have their prose in the main text and their referent in the SI,
or the reverse** — against 40% main-only and 18% SI-only. Two honest qualifications before any
use of that number:

1. **It has no denominator.** The rubric records how many numbers an article exposes to
   checking, not whether they sit in the main text or the SI. So this is a share of *flags*,
   not a *rate*, and high exposure alone would produce it — main-text prose cites appendix
   tables constantly. Splitting the coverage counts by document is a rubric-v2 item.
2. **`\ref` is not the problem.** If main text and appendix are compiled together and the PDF
   split afterward — likely the common workflow — every `\ref` resolves correctly and the
   split is a page extraction.

What survives, and is the actual argument for handles:

> **`\ref` guarantees the number is right, not that the referent is right.** It binds a pointer
> to a *label* and faithfully renders whatever label was typed. A `\ref` aimed at the wrong
> label compiles cleanly, warns about nothing, and prints a confident pointer to the wrong
> table.

The audit's cross-reference errors are predominantly that second kind — semantic, not
numbering. A footnote citing Table A12 for results living in A13 is fully consistent with a
correct `\ref` to a wrong label, and no compilation topology would have caught it.

**A handle binds to a value or a claim, not to a label.** "Table A12 shows no significant
employment effect" can be bound to the employment estimate itself, so aiming the sentence at
the wrong table becomes detectable — the predicate fails against the number the prose actually
asserts. That is a capability `\ref` does not have and structurally cannot acquire. Handles
also happen to be indifferent to which PDF the prose landed in, but that is a convenience, not
the argument.

**Rule: one `pin_provenance.csv` per submission, not per document.** Main text and SI read the
same manifest. Consequences worth stating:

1. A number appearing in both documents is **one handle**, so main-text/SI disagreement on a
   shared quantity becomes structurally impossible rather than merely unlikely. In Study A that
   class was common — an N given as 175 in the main text and 173 throughout the SI; a
   classification rate given as 86% on one SI page and 84% on the next, where the 84% was the
   parameter driving three tables.
2. A claim in the SI may reference operands registered by a main-text model, and vice versa,
   **without a cross-file join**. This is the same single-namespace argument that merged the
   claim and value manifests, applied one level out.
3. A checker can report **per document and in total**, which makes SI coverage visible instead
   of assumed. Appendix material is measurably more error-dense — the paired design found flags
   per checkable number rising 38% once the SI is in scope.

The manifest does not replace cross-referencing and is not a substitute for `\ref` — keep using
it, and `xr` in the rarer case where the appendix really is a separate compilation. `\ref` owns
*pointers*; the manifest owns *values and claims*. The two failure modes are different, and only
the second is ours.

> **Reader-side consequences** of this and of the composition report — what a shipped manifest
> gives a referee, editor, or replicator, and what to ask journals for — are argued separately
> in **`manifest-as-review-interface.md`**. That document needs no format change from this one.

## Status and limits

- **Partly implemented.** `check_pins.py` evaluates inline claim pins (`\pin{claim}{= test}`):
  a boolean result must be `TRUE`, or the check reports a mismatch. Claims stored as `TRUE`/`FALSE`
  rows in the manifest run in one adopting project's own build code and are not yet in the kit.
  `plp.sty` needs **no change** — `\pin` renders slot 1 and ignores slot 2, so a verbal pin compiles today.
- Not every claim reduces to a predicate. "Substantively large" should not have a handle.
- The predicate can itself be inverted — the Battaglini failure one level up. Mitigation is
  the same: it sits beside the claim and is reviewable.
- This is a **convention over an existing capability**, not a new capability:
  `stopifnot()` in a chunk already fails builds. What is added is locality (the assertion sits
  with the sentence), a stated threshold, and a count.
