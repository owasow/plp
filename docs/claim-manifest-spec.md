# Claim manifest spec (v0, draft) — the second manifest

`pin_provenance.csv` records **numbers**: what a value is and where it came from.
`claim_provenance.csv` records **claims**: what a sentence asserts, and whether it holds.

Two manifests because the two things differ in kind. A number has a *value*; a claim has a
*truth value*, and a truth value can flip while every number in the paper stays defensible.

## Document form

```latex
% inline, for a simple condition
The effect is \claim{not statistically significant}{= p_civil >= 0.05}.

% manifest-backed, for anything worth naming
In Sandwich and Guildford, the working class gives
\claim{more split votes}{claim_17} than the middle class.
```

Exactly mirrors `\pin{value}{handle}`: slot 2 is either an inline `=` predicate or a handle
into the manifest. **The manifest-backed form is the one to prefer for real claims**, because
a compound predicate inlined into a sentence destroys the prose it is meant to protect.

## Schema

| column | required | what it is | example |
|---|---|---|---|
| `handle` | yes | unique key; the join target for `\claim{}{handle}` | `claim_17` |
| `claim` | yes | short human description of what is asserted | `WC split-voting exceeds MC in Sandwich` |
| `predicate` | yes | the boolean expression, over handles in `pin_provenance.csv` | `split_wc_sand > split_mc_sand` |
| `operands` | yes | comma-separated `pin_provenance` handles the predicate reads | `split_wc_sand,split_mc_sand` |
| `holds` | yes | evaluated result at generation: `TRUE` / `FALSE` / `NA` | `TRUE` |
| `threshold` | optional | the α, cutoff or tolerance the claim depends on, **stated** | `0.05` |
| `script` | yes | file that evaluated it | `code/04_claims.R` |
| `script_version` | yes | git short SHA at generation | `a1b2c3d` |
| `source` | yes | dataset it derives from | `data/analysis.rds` |
| `generated` | yes | ISO-8601 timestamp | `2026-08-06T14:02:00-0700` |

### Why `holds` is written down

A manifest that only stored the predicate would need the data to say anything. Storing the
**evaluated result** means the row is a durable record of what was checked and what the answer
was at that build — so the claim degrades gracefully when the archive does not survive
(`../notes/executable_citation_2026-08-06.md`: a pin degrades, a link 404s).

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
| `\Sexpr{v["h"]}`, `\pin{val}{h}` | **update** | regenerate; no human needed |
| `\claim{text}{h}` | **interrupt** | if `holds` flips to `FALSE`, **fail the build** and quote the sentence |

The build failure should print the prose, not just the handle:

```
CLAIM FAILED  claim_17  (code/04_claims.R, a1b2c3d)
  predicate : split_wc_sand > split_mc_sand   -> FALSE  (0.093 vs 0.127)
  asserted  : "more split votes"
  at        : paper.Rnw:412
  This sentence needs rewriting, not re-running.
```

That last line is the point. A number can be regenerated; an argument cannot.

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

## Status and limits

- **Draft.** Not implemented; no macro in `plp.sty` yet, no reference checker.
- Not every claim reduces to a predicate. "Substantively large" should not have a handle.
- The predicate can itself be inverted — the Battaglini failure one level up. Mitigation is
  the same: it sits beside the claim and is reviewable.
- This is a **convention over an existing capability**, not a new capability:
  `stopifnot()` in a chunk already fails builds. What is added is locality (the assertion sits
  with the sentence), a stated threshold, and a count.
