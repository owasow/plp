#!/usr/bin/env Rscript
# examples/minimal/analysis.R
# The "analysis" half of the loop: compute a finalized number and record its
# provenance into pin_provenance.csv. Run from this directory:  Rscript analysis.R

source(file.path("..", "..", "scripts", "pin_record.R"))   # defines pin_record()

set.seed(1)
x <- rnorm(200, mean = 3.2, sd = 1)          # stand-in for your real data / model

# Wrap pin_record() around the finalized, formatted number. It writes one row to
# pin_provenance.csv AND returns the value, so `mean_x` holds exactly what was recorded
# -- the "record the value you actually use" discipline, in one line.
mean_x <- pin_record(
  "mean_x", round(mean(x), 2),
  note   = "Mean of the sample outcome",
  source = "simulated in analysis.R (set.seed(1))",
  script = "examples/minimal/analysis.R",
  type   = "mean"
)

cat(sprintf("recorded mean_x = %s  ->  pin_provenance.csv\n", mean_x))
