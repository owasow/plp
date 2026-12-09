# scripts/pin_record.R --- record a reported number + its provenance into pin_provenance.csv.
# Call it INLINE around each finalized number, so the recorded value IS the value you use.
# Emits a plain CSV (platform-independent): R / Python / Stata / knitr / humans all read it.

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

# example (in your analysis script):
# acme_fear <- pin_record("acme_fear", round(fit$acme, 3),
#                         note   = "ACME via fear (mediation effect)",
#                         source = "data/analysis.rds",
#                         script = "code/03_supplementary_analyses.R", type = "coef")
