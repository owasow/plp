# Provenance file spec (v0, beta) — the "bibfile for numbers"

Hand this to the analysis session as the format to target. Goal: emit a single, **script-written**
provenance manifest mapping each reported number to its value and its origin --- the machine-checkable
"bibliography for numbers" behind `\pin{value}{handle}` and `\Sexpr{handle}`. Rationale/background (not
required reading to implement): `manifest_backed_sexpr.md` and `docs/cite-your-numbers.qmd`
§"The bibfile for numbers".

> **Handle slot syntax.** A `\pin{}{}` handle is normally a key in this file. It may instead be
> an **inline derivation** if prefixed with `=` --- `\pin{0.50}{= (hi_riot - lo_riot)/sd_riot}`
> --- whose bare names are handles from this file, so a checker can evaluate it and compare
> against the literal. Full ladder and rules: **`docs/pin-handle-syntax.md`**.

> **Verbal claims live here too.** "Significant", "larger than", "increases" get rows in this
> same file: `value` holds `TRUE`/`FALSE`, and `predicate` / `operands` / `threshold` carry the
> check. One macro (`\pin`), one namespace, dispatch on the predicate's return type. See
> **`docs/claim-manifest-spec.md`** (draft).

## Format decision

- **One canonical file: `pin_provenance.csv`** --- plain UTF-8 CSV, header row, one row per reported number,
  fields quoted where needed (any real CSV writer handles quoting). CSV because every stack reads it
  unaided: R (`read.csv`), Python (`pandas.read_csv`), Stata (`import delimited`), knitr/LaTeX (read then
  `\Sexpr`), a spreadsheet, and a human in a text editor. (TSV is an acceptable drop-in if preferred.)
- **CSV + git = a legible audit trail.** Because it is line-oriented plain text, git diffs it meaningfully:
  a changed number is a *one-line* diff, and the row carries its own `script_version` / `source` /
  `generated`, so *why* a number moved (and from where) is answerable from the file's own history. A binary
  store (`.rds`, `.dta`) throws this away --- git cannot diff it. This diff-visibility is a core reason to
  keep the manifest as text, not just a convenience.
- **Do NOT embed a human-readable commented table and the CSV in one file.** A `#`-comment header is not
  cleanly skippable in Stata's `import delimited`, which breaks the platform-independence requirement. The
  clean way to get *both* readabilities: keep the CSV pure and machine-first, then (optionally) auto-generate
  a pretty human view from it. Canonical machine file + generated human view > one clever dual-format file.

## Schema (columns, in order; `handle` first)

| column | required | what it is | example |
|---|---|---|---|
| `handle` | yes | unique citation key (the join key); snake_case, descriptive; one per *displayed* number — **plus one per quantity any `\pin` predicate references**, displayed or not (see `claim-manifest-spec.md`) | `acme_fear` |
| `value` | yes | the number **exactly as it should appear in prose** (already rounded/formatted by the script) | `-0.033` |
| `note` | yes | plain-English description --- this is the human-readable half | `ACME via fear (mediation effect)` |
| `script` | yes | relative path of the file that produced it | `code/03_supplementary_analyses.R` |
| `chunk` | recommended | the knitr chunk that produced it (auto-filled during a knit); with `script`, it names the row's producer | `mediation-fit` |
| `script_version` | yes | git short SHA at generation (or a file hash if not under git) | `a1b2c3d` |
| `source` | yes | the dataset/source it derives from | `data/analysis.rds` |
| `generated` | yes | ISO-8601 timestamp this row was written | `2026-07-21T08:20:00-0700` |
| `type` | optional | kind of quantity, for audit | `coef` / `se` / `p` / `mean` / `pct` / `n` |
| `value_raw` | optional | full-precision value, for recomputation checks | `-0.032714` |

Key rule: `value` is the **display form** --- the script owns the formatting decision (rounding, leading
zero, `<0.001`), makes it once, and records the exact string that will appear in prose. That way a render
(`\Sexpr{v["handle"]}`) and a pinned literal (`\pin{value}{handle}`) match by exact string, and the
"pin the decision once" discipline is honored. One handle = one displayed value.

## Example `pin_provenance.csv`

```
handle,value,note,script,script_version,source,generated,type
acme_fear,-0.033,ACME via fear (mediation effect),code/03_supplementary_analyses.R,a1b2c3d,data/analysis.rds,2026-07-21T08:20:00-0700,coef
acme_anger,0.007,ACME via anger (mediation effect),code/03_supplementary_analyses.R,a1b2c3d,data/analysis.rds,2026-07-21T08:20:00-0700,coef
pct_mediated,12,Share of total effect mediated (%),code/03_supplementary_analyses.R,a1b2c3d,data/analysis.rds,2026-07-21T08:20:00-0700,pct
```

## The one discipline that makes it trustworthy: the script writes it

The manifest must be **written by the analysis code, never hand-edited** --- that is what keeps it from
lying (it records whatever actually ran). Each script records its numbers at the point of computation; the
helper auto-stamps `script_version` and `generated`. Use it **inline**, so the recorded value *is* the used
value --- a single point of truth:

```r
# pin_record(): upsert one row in pin_provenance.csv by handle, auto-stamping provenance.
pin_record <- function(handle, value, note = "", source = "",
                       script = NA_character_, type = NA_character_,
                       file = "pin_provenance.csv") {
  version <- tryCatch(system("git rev-parse --short HEAD", intern = TRUE, ignore.stderr = TRUE),
                      warning = function(w) NA_character_, error = function(e) NA_character_)
  stamp   <- format(Sys.time(), "%Y-%m-%dT%H:%M:%S%z")
  in_knit <- isTRUE(getOption("knitr.in.progress"))
  if (is.na(script) && in_knit) script <- knitr::current_input()   # the .Rnw/.Rmd/.qmd itself
  chunk   <- if (in_knit) knitr::opts_current$get("label") else NA_character_
  row <- data.frame(handle = handle, value = as.character(value), note = note,
                    script = script, chunk = chunk %||% NA_character_, script_version = version,
                    source = source, generated = stamp, type = type, stringsAsFactors = FALSE)
  .pin_lock(file)                                          # two knits at once: wait, don't overwrite
  on.exit(.pin_unlock(file), add = TRUE)
  old <- if (file.exists(file)) utils::read.csv(file, colClasses = "character") else row[0, ]
  for (col in setdiff(names(row), names(old))) old[[col]] <- rep(NA_character_, nrow(old))  # older manifests
  for (col in setdiff(names(old), names(row))) row[[col]] <- NA_character_                  # extra columns
  old <- old[old$handle != handle, , drop = FALSE]        # upsert by handle
  out <- rbind(old, row[names(old)]); out <- out[order(out$handle), ]
  tmp <- paste0(file, ".tmp", Sys.getpid())               # write beside, then rename: a reader never
  utils::write.csv(out, tmp, row.names = FALSE)            # sees a half-written manifest
  if (!file.rename(tmp, file)) { unlink(tmp); stop("pin_record: could not replace ", file) }
  invisible(value)                                         # returns value -> wrap it around the number
}
# The lock is a directory: dir.create() either makes it or fails, in one step, on every OS.
# A lock older than `stale` seconds is left over from a crashed run and is taken over.
.pin_lock <- function(file, wait = 60, stale = 120) {
  lock <- paste0(file, ".lock"); t0 <- Sys.time()
  while (!dir.create(lock, showWarnings = FALSE)) {
    age <- as.numeric(difftime(Sys.time(), file.mtime(lock), units = "secs"))
    if (!is.na(age) && age > stale) { unlink(lock, recursive = TRUE); next }
    if (as.numeric(difftime(Sys.time(), t0, units = "secs")) > wait)
      stop("pin_record: ", lock, " is held by another run; delete it if no other knit is running")
    Sys.sleep(0.05)
  }
}
.pin_unlock <- function(file) unlink(paste0(file, ".lock"), recursive = TRUE)

if (!exists("%||%")) `%||%` <- function(a, b) if (is.null(a)) b else a

# usage --- record AND use in one line, so the manifest cannot diverge from the paper:
acme_fear <- pin_record("acme_fear", round(fit$acme, 3),
                        note   = "ACME via fear (mediation effect)",
                        source = "data/analysis.rds",
                        script = "code/03_supplementary_analyses.R",
                        type   = "coef")
```

(Inside a knit, `script` and `chunk` fill themselves in. In a standalone script, pass `script`
explicitly; `this.path::this.path()` can auto-detect it. `value_raw` and `type` are optional in v0.
Two knits recording at once take turns through a lock file, and each write replaces the manifest in one
step, so neither loses the other's rows nor reads a half-written file.)

## Retired rows: the manifest only grows

`pin_record()` replaces a row by handle and never deletes one, because a knit cannot rewrite the whole
file without erasing pins from external scripts that did not run. The cost: a pin a script stops making
keeps its last value, and the checker resolves it with no warning. On Overleaf, where the manifest is
the only source, that is a stale number in the paper.

`check_pins.py` reports these rows after every check (it never fails the build over them):

- **Probably superseded.** The row is more than an hour older than the newest row from the same
  producer (`script` + `chunk`), so the producer ran again and did not re-record it. Without a `chunk`
  column the producer is the script alone, and a cached chunk that did not re-run can look superseded.
- **Producer not found.** The `script` path does not exist.
- **Cited nowhere live.** No `\pin`, `pin("...")`, or `\Sexpr` outside a comment uses the key. Often
  normal: a project may record every table cell and cite a few in prose.

A superseded or producer-not-found row that prose still cites is listed first: the paper may be citing a
dead value. `--orphans` lists every row; `--prune` deletes the superseded and producer-not-found rows
that nothing cites and leaves every other line of the file untouched. Pass every file that uses the
manifest (`--also-cites` for scripts that read it directly), or rows still in use can go.

## Optional: the human-readable view (generated, never edited)

If a prettier read than raw CSV is wanted, generate it *from* the CSV --- do not hand-maintain it:

```r
knitr::kable(utils::read.csv("pin_provenance.csv"), format = "pipe")   # -> pin_provenance.md
```

## Reading it back (knitr / Overleaf) — proves the round-trip

```r
prov <- utils::read.csv("pin_provenance.csv", colClasses = "character")
v    <- stats::setNames(prov$value, prov$handle)
# in prose:  \Sexpr{v["acme_fear"]}   ==   \pin{-0.033}{acme_fear}
```

## v0 scope for this beta

- Emit `pin_provenance.csv` with the required columns for the paper's currently-pinned numbers.
- Don't refactor the analysis --- just add `pin_record()` calls where numbers are finalized.
- Commit the CSV to git (it is tiny) so a knitr/Overleaf build and any collaborator can read it.
- It's a prototype: the schema can evolve, but keep it **CSV + handle-keyed + script-stamped**.
- Churn note: `generated` timestamps change every run (proof of freshness, but noisy diffs). Keep them:
  the retired-row report uses them to tell which rows a producer stopped making.

## Roadmap: the larger project (this spec is step 0)

v0 (above): the analysis emits `pin_provenance.csv`. The next two steps wire it into the document --- both
build on the exact same file, no format change.

**Step 1 --- make `\Sexpr` read from the provenance file.** Add a tiny accessor + a setup chunk (base R
only, so it runs anywhere):

```r
<<provenance, echo=FALSE>>=
.prov <- utils::read.csv("pin_provenance.csv", colClasses = "character")
.pv   <- stats::setNames(.prov$value, .prov$handle)
pin   <- function(h) {                                   # warm accessor, mirrors the \pin{}{} macro
  if (!h %in% names(.pv)) stop("unknown handle: ", h)    # a typo'd handle FAILS the build (free check)
  unname(.pv[h])
}
@
```
Then in prose: `\Sexpr{pin("acme_fear")}` renders `-0.033` from the manifest. Intentional parallel: R
`pin("h")` is the warm face, LaTeX `\pin{value}{h}` the cold face --- same handle, same file. The `stop()`
on an unknown handle turns a mistyped handle into a build error, which is what you want.

**Step 2 --- make Overleaf render it.** Overleaf runs knitr on `.Rnw`, so:
- Commit `pin_provenance.csv` to the repo (Overleaf reads it through git).
- Keep the `provenance` setup chunk **base-R only** (no `readr`/`dplyr`) so Overleaf's R needs no package
  installs.
- **The provenance chunk must RUN on Overleaf** (it only needs the small CSV) --- do NOT switch it off there.
  Switch off only the *heavy* analysis chunks (they skip when the data file is absent, as on Overleaf).
- Result: Overleaf renders every `\Sexpr{pin("...")}` from the committed CSV --- no data, no models, no
  package installs. Numbers stay current for the non-R coauthors editing prose.

**Lifecycle (draft warm → publish cold).** The Overleaf/`\Sexpr` build is for drafting and collaboration.
For submission (journals/arXiv will not run knitr), bake down: a script reads the *same* manifest and writes
`\pin{value}{handle}` literals into a static `.tex`. Same file, same handles, both directions. Provenance
WRITING (`pin_record`) is always local, in the analysis; Overleaf only READS. Never write the manifest on
Overleaf.

## `\hardcode` / demarcation --- the light middle rung (only a little provenance)

Between PIN (full provenance) and LEAVE (nothing) sits the deliberate-but-stable literal: an assumption, a
threshold, a magic constant. It warrants *flagging*, not a computation link. Keep it light:

- **Markup:** `\hardcode{value}{reason}` --- an inert macro (`\newcommand{\hardcode}[2]{#1}`) that renders the
  *value* (Overleaf-safe, like `\pin`) with the *reason* greppable but unrendered; or a `% HARDCODE: reason`
  comment beside a plain literal. Either way, `grep hardcode` / `grep '% HARDCODE'` yields a complete
  inventory of deliberate literals and *why* each was chosen.
- **Provenance: yes, but only a little.** A human reason, not a manifest link. Giving `\hardcode` a full
  script/version stamp and a round-trip check would collapse it into PIN and defeat the point. The reason
  *is* its provenance: "α convention"; "assumed 5% attrition, see memo".
- **Optional v1 --- one inventory.** For a single audit of *all* reported numbers, log hardcodes to the same
  `pin_provenance.csv` with `type=hardcode`, the `reason` in `note`, and empty `script`/`script_version`
  (they have none, by design). The manifest then lists everything --- PINs fully provenanced, HARDCODEs
  flagged-but-unlinked --- and the empty provenance columns are themselves the signal "deliberate
  literal, not a computed result."

Keeps the four-state continuum intact in the tooling: LIVE (compute) / PIN (link + check) / HARDCODE
(flag + reason) / LEAVE (nothing).
