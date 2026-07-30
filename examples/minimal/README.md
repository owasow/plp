# Minimal PLP loop

The smallest end-to-end example: **compute a number, record its provenance, cite it five ways.**

## Run it

```sh
Rscript analysis.R                              # 1. compute + record  -> pin_provenance.csv
Rscript -e 'rmarkdown::render("report.Rmd")'    # 2. knit the report   -> report.pdf
```

(Or open `report.Rmd` in RStudio and click **Knit**.) Run both from *this* directory.

## The files

| file | role |
|---|---|
| `analysis.R` | wraps `pin_record()` around a finalized number → one row in the manifest |
| `pin_provenance.csv` | the manifest ("bibfile for numbers"), committed so the report knits *before* you re-run the analysis |
| `report.Rmd` | the five ways to report a number: LIVE / WARM / PIN / HARDCODE / LEAVE |
| `header.tex` | supplies the `\pin` / `\hardcode` macros (inline here; use `\usepackage{plp}` in a real project) |

## The point

`report.Rmd` has a `HAVE_DATA` switch. With it **TRUE**, the LIVE number computes from the data.
Flip it **FALSE** — simulating Overleaf, arXiv, or a coauthor without your data — and the LIVE
line goes dark while **WARM** and **PIN** still render the right number, because they read the
manifest, not the data. That portability is what a pin buys.

## Adapting it to your project

- Swap the toy `set.seed(1)` data for your real analysis; keep the `pin_record()` wrapper around each finalized number.
- Point `header.tex` at the real `../../latex/plp.sty` (`\usepackage{plp}`) instead of inlining the macros.
- In an **`.Rmd`**, inline computed numbers use `` `r ...` `` / `` `r pin("handle")` ``; the cold `\pin{value}{handle}` literal and `\hardcode{}{}` are raw LaTeX and drop into PDF output unchanged. (In an **`.Rnw`** you'd instead use `\Sexpr{...}` / `\Sexpr{pin("handle")}` — see `../../chunks/`.)
