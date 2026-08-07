# Pre-submission checklist: numbers in prose

Ten checks, ordered by **how often they actually find something**. Every item is here
because it was observed in a random sample of 160 political science articles from two
leading journals — not because it seemed prudent. Rates are the share of papers with at
least one candidate error of that kind.

**Two honest caveats before you start.**

1. These are **AI-screened candidates**, human-verified only in part. Roughly **one in
   three substantive candidates does not survive a hostile second look** — significance
   conventions vary, "the omitted category" explains a lot, and some apparent errors are
   the reader's. Expect false alarms. The check is cheap; confirming is the work.
2. **This checklist is the degraded mode.** If your numbers are bound to a manifest
   (`docs/pin-handle-syntax.md`), checks 4–6 and most of 7–9 run automatically on every
   build and you never do them by hand. This list is for the manuscript you are shipping
   *now*, in Word or in a hurry. Its real job is to make you want the mechanism.

Overall: **91% of sampled papers had at least one candidate error; 74% had at least one
substantive one.** Assume you have some. The question is which.

---

## Tier 1 — highest substantive yield. Do these even if you do nothing else.

### ☐ 1. Every significance claim, against the table it comes from
**37% of papers had a substantive candidate here — the single highest-yield check, and
98% of flags in this class were judged consequential.**

Check every "significant," "not significant," "marginally," "precisely estimated,"
`p < .05`, and every star count. Recompute `b/se` and compare to the stars actually
printed. Confirm the threshold the *table note* declares matches the one the *sentence*
assumes, and that one-tailed vs two-tailed is consistent between them.

*Observed:* a paper described an interaction as "marginally significant (at 0.1
one-tailed)" where the coefficient carried no marker at all in a table whose note
declared two-tailed thresholds. The companion claim in the same sentence was correct.

*Why it tops the list:* significance is the one number class where being wrong changes
the reader's conclusion almost by construction. It is also the most refutable — 33% of
these candidates died on review — so verify before you rewrite.

### ☐ 2. Every number you computed *between* the table and the sentence
**33% of papers had a substantive candidate here.**

Any ratio, percentage change, "X times larger," "in standard deviation units," sum of
two coefficients, `exp(b) − 1`, or effect expressed as a headcount. These are
**last-mile calculations**: the table has the inputs, the script has the inputs, and the
arithmetic between them exists nowhere but your head.

For each one, write the operation down explicitly and redo it — including which
denominator you used.

*Observed:* an effect divided by a standard deviation gave 62%, reported as "almost
80%"; the same operation two paragraphs later disagreed with both the table and itself.
Another paper described a treatment effect as "more than 50%" on one page and "almost
50%" on the next; the table implies 44.6%.

*The fix that scales:* compute it in the script and pin the result. Do not do the last
calculation by hand.

### ☐ 3. Every direction word
**16% of papers, and 88% of those flags were substantive — small class, high stakes.**

"Higher," "lower," "increases," "more likely," "treatment group," "positive." Confirm
the sign in the table and confirm the *labels*: which arm is treatment, which category
is omitted.

*Observed:* directional errors cluster in **control variables** rather than headline
results — the coefficients nobody re-reads. Check the ones you stopped caring about.

---

## Tier 2 — high volume, near-zero cost.

### ☐ 4. Cross-references, captions, and table headers
**61% of papers — the largest single class.**

Does "Table 3" point at Table 3? Does a caption describe the table above it, or the one
it was copied from? Does a column header name a transform that was actually applied?
Does an SI page reference land on the right page?

*Observed:* a caption carried over from the preceding table; a header naming a log
transform that was not applied; text pointing to an appendix table that does not
discuss the quantity claimed.

*Note:* these are **not** fixed by pinning — they need regeneration or real
cross-reference machinery. In Word, `\ref{}` is unavailable, which is exactly why this
class is the biggest.

### ☐ 5. Every sample size, and make them reconcile
**37% of papers.** Mostly cosmetic — but when it goes wrong it goes badly wrong.

Every N in prose, in the abstract, in table footers, in arm descriptions. Add up
subgroups and confirm they equal the total. Confirm treatment + control = N.

*Observed:* one paper's abstract reported 9,928 respondents; its own summary-statistics
tables sum to 10,726. The prose was internally consistent — county counts *and* the
three treatment arms both summed to exactly 9,928 — so the 798-person gap sat squarely
between prose and tables. Two of the four county figures were digit transpositions.

*The canonical fix:* `\Sexpr{nrow(df)}`. One N, computed once, referenced everywhere.

### ☐ 6. Rounding, once, consistently
**24% of papers. Zero were substantive — but they are free to fix.**

Pick a precision and hold it. Check that a value rounded in prose matches the table
under *one* rule.

*Observed:* four allocations from a single table row rounded in one sentence with no
consistent rule — two up from `.29` and `.39`, two down from `.65` and `.87`. Elsewhere,
a coefficient of −0.136 reported as "13 percentage points" in eight places: not eight
errors, one decision propagated by hand — and eight places to miss if you ever re-round.

---

## Tier 3 — cross-cutting checks that catch what the classes miss.

### ☐ 7. Read the abstract against the body, as a stranger
Abstracts are rewritten last, often at an editor's prompting, and are the most-read
sentences you will publish.

*Observed:* an abstract giving a date range of 2005–16 while the body said 2004–16
twice, and the summary statistics said 2005; a headline effect reported as 10% in the
abstract and 12 percentage points twice in the body.

### ☐ 8. Arithmetic identities on your own numbers
Closed-form checks needing nothing external. Subgroups sum to the total. Shares sum to
100. Percentages and counts agree with each other.

*Observed:* three partitions of one 1,276-person sample summing to 1,359, 1,282 and
1,362 — while the gender split reconciled exactly, which identified the true
denominator.

### ☐ 9. Read one variable *across* all your tables
Pick a control that appears in every model. Its coefficient and standard error should
move a little, not jump.

*Observed:* in one appendix table, two rows sat under each other's labels. The tell was
the standard error — 0.04 belonged to the lagged dependent variable in all eight of the
paper's other tables. **No prose sentence cited that table**, so no prose↔table check
could ever have caught it. This one is invisible to AI screeners and to journal audits
alike; only the author is positioned to notice.

### ☐ 10. Find where you did it right, and be consistent
Most papers that get something wrong do the same thing correctly elsewhere — state the
derivation rule, report the CI, name the denominator. That is your own internal control.

If you defined a quantity on page 4 (`β₁ + β₂`), confirm you used that definition on
page 6. *Observed:* one paper defined its derivation rule explicitly and violated it two
pages later.

---

## After the checklist

If running this was tedious, that is the finding. Checks 1, 2, 3, 5, 6, 8 and 10 are all
mechanical given a manifest — a number bound to its computation cannot drift from it, and
a claim bound to a predicate (`\pin{the effect is precisely identified (p < 0.01)}{= p_treat < 0.01}`)
fails the build rather than reaching a referee.

What stays manual is 4 (cross-references), 9 (cross-table invariants), and judgment about
whether the *sentence* around a correct number says the right thing.

See `pin-handle-syntax.md` for the ladder and `../scripts/check_pins.py` to run the
deterministic half.
