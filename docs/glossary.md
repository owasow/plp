# Glossary

One definition for each term the kit uses. When a project needs a new term, add it here
rather than coining it in project notes, where it will drift from the kit like any other
unshared lesson.

## The three verbs

**pin.** Cite a number by its key. In LaTeX, `\pin{0.55}{education_effect}` prints `0.55`;
the key stays in the source, invisible to readers. Also the noun: "the paper has 180 pins."

**check.** Compare every pin with the manifest. `scripts/check_pins.py` reports each pin that
matches, each that doesn't, and a count of numbers left unpinned. It runs on your computer,
not on Overleaf.

**repin.** After drift, rewrite each pin's value from the manifest, keeping its key:
`\pin{0.55}{education_effect}` becomes `\pin{0.60}{education_effect}`. The kit does not yet
ship a repin tool; today the check lists what to change and you edit by hand. Some project
notes call this *relocking*; repin replaces that term.

## The pieces

**key** (also **handle**). The name of a reported quantity, such as `education_effect`. It
should match the name the quantity carries in your code. The site says *key*; the specs say
*handle*. They mean the same thing.

**manifest.** The file, usually `pin_provenance.csv`, with one row per reported number: its
key, its value, the script that produced it, that script's version, the data it came from,
and when it was written. Your analysis writes it; nobody edits it by hand. Also called the
*provenance file*. See the [provenance file spec](provenance-file-spec.md).

**record.** Write a number's row into the manifest, as `pin_record()` does in
`scripts/pin_record.R`. Recording returns the value, so the number you record is the number
you use.

**drift.** A pinned value that no longer matches the manifest, usually because the analysis
changed after the sentence was written. The check finds it; a repin fixes it.

**retired row.** A manifest row its script no longer makes. Recording never deletes rows, so
a retired row keeps its last value and still resolves. The check lists retired rows, flags
any that prose still cites, and `--prune` removes the rest. See
[retired rows](provenance-file-spec.md#retired-rows-the-manifest-only-grows).

**claim pin.** A pin whose second slot is a test rather than a key:
`\pin{significant}{= p_treat < 0.05}`. The test must come out `TRUE`, or the check fails. The
check tests the test, not the wording, so write the test to say what the sentence says. See
[how claim pins work](pin-handle-syntax.md#what-rung-3-catches-and-what-it-does-not).

**derived pin.** A pin whose second slot is arithmetic over keys:
`\pin{23.7}{= 100*(strong/weak - 1)}`. The check computes the expression and compares it with
the printed value, which catches mistakes in the last calculation between table and sentence.

**hardcode.** A number deliberately left unlinked, marked so it can be found:
`\hardcode{0.05}{alpha}`. Use it for constants and for numbers with no script behind them.
The check counts hardcodes separately from undeclared numbers.

## Ways to report a number

**The five forms**, from most live to least:

| form | what it is |
|---|---|
| LIVE | computed in the document from the data, as with `` `r mean(x)` `` or `\Sexpr{}` |
| WARM | read from the manifest at build time, as with `` `r pin("key")` `` |
| PIN | `\pin{value}{key}`: plain LaTeX, checked against the manifest |
| HARDCODE | `\hardcode{value}{reason}`: deliberate, unlinked, findable |
| LEAVE | plain text, for a fixed fact with no computation behind it |

**rung.** The specs number the ways a number can appear in prose, from 1 (computed live) to
5 (declared but unlinked). Rung 2 is a pin to a key; rung 3 is a derived or claim pin. See
[the ladder](pin-handle-syntax.md#the-ladder).

**the three levels.** How far a project adopts the method: **pin** each number, keep a
**manifest** that the check enforces, and **commit** the manifest so every value has a
history. Each level is useful without the next.

## Builds

**warm build.** A build with the data and the full analysis present, usually on your own
computer. Numbers can be computed live.

**cold build** (also **static build**). A build without the data, as on Overleaf or a
coauthor's laptop. It reads the manifest and committed tables and figures instead of
running the analysis.

**clean build.** A warm build from scratch: clear every cache, run every chunk, and run every
external script, so every value is recomputed and every manifest row is re-recorded. Rows a
clean build doesn't re-record are retired.

**cache.** A saved result, such as a fitted model, reused instead of recomputed. A cache is a
stored stand-in for a live computation, so it can go stale like a typed number.

## How the kit grows

**recipe.** A short answer to a question that came up in a real project, written so the next
project can reuse it. See [the recipes](recipes/README.md).

**vendoring.** Copying kit files into a project and recording which kit version they came
from, so the project's build never depends on the kit's folder.

**lesson capture.** Recording a lesson learned in a project, in that project's
`notes/plp_lessons.md`, so it can move into the kit.

**sweep.** Periodically reading every project's lessons and moving the general ones into
the kit as recipes, fixes, or glossary entries.

## The method

**literate programming.** Writing prose and code in one file, with numbers computed in place,
as in R Markdown, Quarto, or Jupyter. Named by Donald Knuth in 1984.

**pragmatic literate programming.** Literate programming that allows shortcuts, such as
caches, frozen values, and typed numbers, as long as each one is marked, checkable, and
reversible. The kit calls this *disciplined impurity*: impure but auditable.

**cite your numbers.** The practice at the center of the kit: give every number in your
prose a citation to the computation that produced it, as you would for a claim from the
literature.
