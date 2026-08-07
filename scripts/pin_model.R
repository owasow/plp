# scripts/pin_model.R --- register a fitted model's quantities as manifest handles.
#
# WHY: a \pin{}{} predicate must be resolvable. `\pin{not significant}{= p < .05}` is not a
# check -- `p` is a transient local and a paper has dozens. Every operand has to be a handle
# in pin_provenance.csv, carrying its own script / version / source.
#
# Writing those rows by hand does not scale: claims lean on p-values, SEs and Ns that the
# prose never prints. So register the whole fit in one call and let the naming convention
# supply the operands.
#
# CONVENTION:  <stat>_<term>_<model>   e.g.  b_civilrights_m3, se_civilrights_m3,
#                                            p_civilrights_m3, n_m3
#
# Depends on pin_record() from scripts/pin_record.R.

pin_model <- function(fit, model, terms = NULL, stats = c("b", "se", "p"),
                      source = "", script = NA_character_, digits = 3,
                      file = "pin_provenance.csv") {
  co <- summary(fit)$coefficients
  if (is.null(terms)) terms <- rownames(co)
  missing <- setdiff(terms, rownames(co))
  if (length(missing))
    stop("pin_model: term(s) not in model ", model, ": ", paste(missing, collapse = ", "))

  col <- c(b = 1L, se = 2L, p = 4L)                  # standard summary() layout
  slug <- function(x) gsub("[^a-z0-9]+", "_", tolower(x))

  for (tm in terms) for (st in stats) {
    pin_record(handle = paste(st, slug(tm), model, sep = "_"),
               value  = round(unname(co[tm, col[[st]]]), digits),
               note   = paste0(c(b = "coefficient", se = "standard error",
                                 p = "p-value")[[st]], " for '", tm, "' in ", model),
               source = source, script = script, type = st, file = file)
  }
  # N: needed by nearly every claim about a model, and never printed in prose.
  n <- tryCatch(stats::nobs(fit), error = function(e) NA_integer_)
  pin_record(paste0("n_", model), n, note = paste("observations in", model),
             source = source, script = script, type = "n", file = file)

  invisible(fit)                                     # pipe-friendly
}

# ---------------------------------------------------------------------------
# example (in your analysis script):
#
#   m3 <- lm(support ~ civilrights + controls, data = d)
#   pin_model(m3, model = "m3", terms = "civilrights",
#             source = "data/analysis.rds", script = "code/02_models.R")
#
# emits four rows:
#   b_civilrights_m3, se_civilrights_m3, p_civilrights_m3, n_m3
#
# which a claim can then reference, with provenance:
#
#   The effect is \pin{not statistically significant}{= p_civilrights_m3 >= 0.05}.
#   \pin{the result is precisely identified (p < 0.01)}{= p_civilrights_m3 < 0.01}
#
# and a comparison across models:
#
#   \pin{larger among Democrats}{= b_treat_mdem > b_treat_mrep}
