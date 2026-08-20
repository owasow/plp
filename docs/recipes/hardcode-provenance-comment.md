# The dated `% HARDCODE` comment --- provenance for a hand-kept literal

**Question it answers:** some numbers in a manuscript are not pinned to a live source ---
a value from a model you do not refit every build, a figure read once off a table, a
descriptive share. The kit's `\hardcode{value}{reason}` macro makes such a literal
*visible and greppable* in the typeset output. But "reason" is one phrase, and when the
number later looks wrong that phrase rarely tells you enough to re-derive it. What should
travel *with* a hand-kept number so a future reader can reproduce or refute it?

## The principle

A hardcoded literal is a promise with no enforcement: nothing recomputes it, so its only
defence against rot is the paper trail beside it. Make that trail carry the whole
re-derivation path --- **producing script, the table or tag it came from, the exact
computation, a date, and what it superseded** --- as a structured comment next to the
number. The macro is for the *reader* (typeset, checkable); the comment is for the
*author* (the recipe to rebuild the value). Neither replaces the other.

## The grammar

    % HARDCODE <value or id> = <derivation> (<script>; <tag or table>). @<date> (<what changed>)

Read as: *this literal equals this computation, produced by this script at this anchor,
recorded on this date, having superseded that.* The fields are conventional, not parsed
--- write the ones that carry weight. Two habits earn their keep:

- **A re-derive trigger** --- name the script or data file whose change invalidates the
  number ("Re-derive if <script/data> changes"), so a regeneration has a checklist.
- **A supersession trail** --- keep the old value and why it changed ("[was X under <old
  spec>]"), so a reviewer's "didn't this used to say...?" is already answered, and a
  diff of the comment shows the number's history in place.

## Examples (from the originating deployment, lightly genericized)

A headline contrast, carrying its supersession history:

    % HARDCODE 78% = schools model-6 contrast [was 69% under the old control vintage]
    %   (protest_log.R; full derivation at the OLS-headline tag). @2026-06-19

A diagnostic with an explicit re-derive trigger:

    % HARDCODE Sargan p = 0.9273 (2dp -> 0.93) [was 0.78 under the prior outcome coding]
    %   (iv_diagnostics.R; tab:iv-diag-summary). @2026-06-19  Re-derive if iv_diagnostics.R
    %   or the merged IV dataset changes.

A descriptive figure, flagged low-sensitivity so a regen audit can skip it:

    % HARDCODE NAACP-by-1956 = 41% of the 14-state counties (vs 23% by 1950)
    %   (mediation_naacp.R). @2026-06-13 (descriptive, low regen-sensitivity)

## Relationship to the `\hardcode` macro

They are companions, not alternatives:

- `\hardcode{0.93}{Sargan p}` sits **in the prose** --- it typesets the number and is
  greppable in the `.tex`, so the value is visible and checkable at the point of use.
- The `% HARDCODE ...` comment sits **beside it in the `.Rnw`** --- it is the
  re-derivation recipe, invisible in the PDF for as long as it needs to be.

Rule of thumb: the macro makes a hand-kept number *findable and legible*; the dated
comment makes it *reproducible*. A hardcoded value in a serious manuscript should carry
both. (Where the value can instead be pinned to a live source, prefer `\pin` /
`\Sexpr{pin("...")}` --- the comment grammar is for the residual that genuinely cannot
be pinned.)

## The re-verify ritual it enables

Because every tag begins with the same token, one grep --- `grep "% HARDCODE"` --- lists
every hand-kept number with its re-derivation path attached. After any data regeneration
or spec change, that list *is* the re-verify checklist: walk it, re-run the named script,
update the value and its supersession trail. The dated comment is what turns a scatter of
loose literals into an auditable set.

---

*Provenance: black_education deployment --- ~30 dated `% HARDCODE` tags carrying
script / tag / date / supersession trails, and the grep-the-tag re-verify checklist run
after each regeneration. Migrated 2026-08-20.*
