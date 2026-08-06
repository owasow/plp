# Pin handle syntax (v0.2) — what goes in the second slot

`\pin{value}{handle}` renders `value`. The second slot declares **where the number came
from**. This document defines what may appear there.

The design rule, in one line:

> **Anything may go in the handle slot. What may not happen is ambiguity about which kind of
> thing it is.**

## The ladder

Five ways a number can appear in prose. Each rung buys a specific class of error, so you can
tell an author exactly what they get for climbing.

**This is not a single ranking.** Two properties vary independently. `\Sexpr` cannot go
stale, but the number is not in the source — nobody can eyeball it before a build. A pin
shows **both** the value and the recipe, which is what makes the ordinary proofreading catch
possible: *that number looks too big → oh, that's weak over strong.* The suspicion comes from
the value, the diagnosis from the expression, and **neither half finds the error alone.**

So `\pin{value}{= expr}` is the recommended **default for reported numbers in prose**.
Reserve `\Sexpr` for values that must never be stale and are not individually proofread —
inline counts, dates, generated table cells.

| # | form | provenance | a checker can… |
|---|---|---|---|
| 1 | `\Sexpr{v["acme_fear"]}` | live | nothing to check — it regenerates |
| 2 | `\pin{-0.033}{acme_fear}` | manifest row | compare the literal to `value` in `pin_provenance.csv` |
| **3** | `\pin{0.237}{= strong/weak - 1}` | **inline derivation** | **evaluate over manifest handles and compare to the literal** |
| 4 | `\pin{0.237}{= strong/weak - 1}` *(handles absent)* | recipe only | record it; report as unresolved |
| 5 | `\pin{0.237}{~ ratio of Table 3 cols 1 and 4}` *or* `\hardcode{0.237}{ratio of …}` | declared none | count it |
| — | `0.237` | **undeclared** | nothing — and nothing marks it |

Rungs 1, 2 and 5 already exist in the kit. **Rung 3 is the addition.**

### The duplication is deliberate

`\pin{23.70}{= 100*(strong/weak - 1)}` stores one quantity twice, which offends the instinct
never to repeat what can be computed. The second copy is not waste — **it is a check digit.**
Two representations in different notations that must agree; disagreement is mechanically
detectable and diagnostic (either the data moved and the literal is stale, or the derivation
is mis-stated). This is double-entry bookkeeping applied to prose: controlled redundancy is
how you make error visible in a system where errors are inevitable and inspection is
expensive.

A pin is therefore not a degraded `\Sexpr`. It is `\Sexpr` **plus a check digit** — and one
legible to a human as well as a machine.

## Rung 3: the `=` form

A handle beginning with `=` is an **expression**, not a lookup.

```latex
Weak ties carry a \pin{23.70}{= 100*(strong_tie/weak_tie - 1)}\% larger coefficient.
The effect is \pin{0.50}{= (hi_riot - lo_riot)/sd_riot} standard deviations.
```

**Why this rung matters most.** A rung-2 pin binds a number that was *transcribed* from a
table. But the errors that change conclusions are the ones computed *between* the table and
the sentence — a ratio, a difference, a percent change, a rescaling — and those are all
multi-term. Rung 3 is the only rung that records the arithmetic itself.

### Rules

1. **Pure expression.** Operators, numeric literals, manifest handles, and whitelisted
   functions (`log`, `exp`, `abs`, `sqrt`, `round`). No assignment, no function definition,
   no I/O, no `system`. The slot is inert at build time (below), but rung-3 handles are
   *evaluated* by the checker, so they must be safe to evaluate.
2. **One line.** If a derivation does not fit on one line, it belongs in the analysis script
   and its result deserves its own handle. This is a forcing rule, not a restriction: the pin
   slot is for the last mile, not for the analysis.
3. **Bare names are manifest handles.** `strong_tie` means the handle `strong_tie` in
   `pin_provenance.csv`. If a name does not resolve, the pin **degrades to rung 4** — still
   recorded, reported as unresolved, never an error.
4. **Prose takes `~`, not `=`.** `\pin{0.237}{= ratio of the two columns}` is not an
   expression. Write `\pin{0.237}{~ ratio of the two columns}` — or `\hardcode{0.237}{…}`,
   which is exactly equivalent (see below).

### `\pin` as the universal tag

`\pin{value}{~ reason}` and `\hardcode{value}{reason}` mean the same thing, are counted the
same by the checker, and both remain supported. The `~` form exists so that **one macro can
carry every case**, and that is worth more than it first appears:

- **One thing to learn.** An author adopts `\pin{value}{…}` and never needs a second command.
  The sigil, not the macro name, carries the tier.
- **One thing to grep.** `\pin{` finds every declared number in the manuscript, hardcodes
  included. With two macros that is two greps, and it is easy to forget the second.
- **★ The edit path is a single field.** A number usually starts as a hardcode and gets
  scripted later. With one macro that promotion is editing the second argument:
  `{~ eyeballed from Table 3}` → `{= a/b - 1}` → `{acme_fear}`. With two macros you must also
  swap the command. Small friction, but friction is what decides adoption — the whole reason
  `\ref{}` goes unused in toolchains where it is awkward.

Use `\hardcode` when you want the declaration to shout in the source; use `\pin{}{~ …}` when
you want uniformity. Neither is deprecated.

### Never executed at build time

`plp.sty` prints the first argument and ignores the second. A document must compile with no
R, no manifest, and no network — on Overleaf, on arXiv, at a typesetter. Verification is a
**separate pass** (`pin check`), so a build never breaks because a handle went missing.

## What rung 3 catches, and what it does not

Stated precisely, because the distinction is the point.

**Caught — a wrong operand.** An author reports an effect as "0.86 standard deviations" but
divided by the outcome's *mean* rather than its SD. Writing
`\pin{0.86}{= (hi - lo)/sd_riot}` forces the denominator to be named; the checker evaluates
it, gets 0.50, and flags the mismatch. **The rung works by making operands explicit.**

**Not caught *automatically* — a wrong sentence.** An author computes `strong/weak - 1 =
23.70%` correctly and then writes "*weak* ties have a 23.70% higher impact." The expression
evaluates, the literal matches, and an arithmetic checker is satisfied. The error is in the
surrounding words.

**But it becomes reviewable**, which it is not today. With the derivation printed beside the
claim, any reader — coauthor, referee, copy editor, or a lint pass — can ask the obvious
question:

> "weak ties have a 23.70% higher impact" … `= 100*(strong/weak - 1)`
> **Are you sure `strong/weak`?**

Nobody can ask that of a bare literal, because the operation exists only in the author's head.
Writing the derivation down converts a private act into a reviewable assertion. That is the
same bargain as the rest of the kit: **not prevention, detectability.**

| what catches it | wrong operand | wrong direction |
|---|---|---|
| evaluate expression vs literal | **yes** | no |
| review expression vs sentence | yes | **yes** |
| pin the predicate (below) | yes | yes, mechanically |

Full mechanical coverage needs the next idea up: **pin the predicate**, so the comparison
itself is computed rather than asserted.

```latex
\Sexpr{if (strong_tie > weak_tie) "Strong" else "Weak"} ties carry a
\pin{23.70}{= 100*(max(strong_tie,weak_tie)/min(strong_tie,weak_tie) - 1)}\% larger coefficient.
```

Anything a script can decide — a direction, a threshold, a comparison, a superlative — can be
bound to its computation. **What must be hand-written is only what cannot be derived.**

## Reporting: composition, not pass/fail

`pin check` should report the **distribution**, not a verdict:

```
47 reported numbers
  19  live (\Sexpr)
  12  pinned to a manifest handle
   6  derived, verified
   3  derived, handles unresolved
   4  declared hardcodes
   3  undeclared literals
```

A threshold invites gaming; a composition does not. A manifest padded with declared hardcodes
announces itself in the third-from-last line. This mirrors how the field treats
pre-registration: disclosure beats a bar.

## Compatibility

- `plp.sty` is unchanged in behaviour — both macros still render argument one and ignore
  argument two. A rung-3 pin compiles anywhere a rung-2 pin does.
- Existing rung-2 pins keep working; `=` is reserved as the first character of a handle, and
  `pin_provenance.csv` handles are snake_case, so no existing handle can collide.
- Word and other non-text toolchains cannot use any of this. The degraded-mode guidance
  (keep a numbers table in the script, paste from one place, mark hardcodes visibly) still
  applies, and the composition report is still meaningful if the manifest is maintained by
  hand.
