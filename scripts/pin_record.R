# scripts/pin_record.R --- record a reported number + its provenance into pin_provenance.csv.
# Call it INLINE around each finalized number, so the recorded value IS the value you use.
# Emits a plain CSV (platform-independent): R / Python / Stata / knitr / humans all read it.

pin_record <- function(handle, value, note = "", source = "",
                       script = NA_character_, type = NA_character_,
                       file = "pin_provenance.csv") {
  version <- tryCatch(system("git rev-parse --short HEAD", intern = TRUE),
                      warning = function(w) NA_character_, error = function(e) NA_character_)
  stamp   <- format(Sys.time(), "%Y-%m-%dT%H:%M:%S%z")
  row <- data.frame(handle = handle, value = as.character(value), note = note,
                    script = script, script_version = version, source = source,
                    generated = stamp, type = type, stringsAsFactors = FALSE)
  old <- if (file.exists(file)) utils::read.csv(file, colClasses = "character") else row[0, ]
  old <- old[old$handle != handle, , drop = FALSE]        # upsert by handle
  out <- rbind(old, row); out <- out[order(out$handle), ]
  utils::write.csv(out, file, row.names = FALSE)
  invisible(value)                                         # returns value -> wrap it around the number
}

# example (in your analysis script):
# acme_fear <- pin_record("acme_fear", round(fit$acme, 3),
#                         note   = "ACME via fear (mediation effect)",
#                         source = "data/analysis.rds",
#                         script = "code/03_supplementary_analyses.R", type = "coef")
