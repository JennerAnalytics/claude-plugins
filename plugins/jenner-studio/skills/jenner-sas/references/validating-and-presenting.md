# Validating and presenting results

## 1. Run and read the log

Run with `scripts/run.sh program.sas out/` (or read `/api/results?item=<id>` in Studio).

A run is clean only when all of these hold:

- The exit code is 0 (1 means at least one WARNING, 2 at least one ERROR).
- There are no ERROR lines.
- There are no WARNING lines, or each one is understood and written down as acceptable.
- None of these NOTEs appear, because each one usually means a bug:
  - `uninitialized` (a misspelled or missing variable)
  - `values have been converted` (implicit type conversion)
  - `Missing values were generated` (arithmetic on missing values you may not expect)
  - `Invalid data` or `Invalid argument` (bad input or a wrong informat)
  - `repeats of BY values` (a many-to-many MERGE)
  - `Division by zero`
  - `W.D format was too small` (numbers printed as stars or in E notation)
  - `The SAS System stopped processing` or `may be incomplete`
- Every step read and wrote the number of observations you expect. Check the `has N
  observations` NOTEs against what the data should contain.
- Statistical procedures say they converged, and give no NOTEs about singular or
  not-positive-definite matrices, quasi-separation, or estimates at a boundary.

Fix the cause, run again, and repeat until the log is clean.

A WARNING that an ODS OUTPUT table "was not created" means the table name is wrong. Run
the step once with `ods trace on;` and use the name the log shows. Don't guess table names.

### Small data and separation

When a logistic or other categorical model reports complete or quasi-complete separation,
or the data are small, the usual maximum likelihood estimates, Wald tests and Wald-based
selection (SELECTION= in LOGISTIC, LOGSELECT, HPLOGISTIC) are not reliable. Don't report
them. Instead:

- Fit Firth's penalized likelihood (`model ... / firth clparm=pl clodds=pl;` in LOGISTIC),
  or exact logistic regression (the EXACT statement) when the data are small enough.
- Use profile-likelihood confidence intervals and likelihood-ratio tests, not Wald ones.
- Choose variables with likelihood-ratio tests or subject knowledge, and say how.
- Tell the user about the separation: which variable separates the outcome, and that
  effect sizes are unstable.

The same care applies to mixed models that do not converge or hit a boundary, and to any
model with few events per parameter.

## 2. Check the results

The program running cleanly does not make its numbers right. Before you report results:

- **Run the tests** (`references/testing.md`).
- **Cross-check key numbers another way.** A total from PROC MEANS against the same total
  from PROC SQL; row counts against the source; a model's predicted mean against the
  observed mean; percentages that should add to 100.
- **Check that the results make sense.** Signs and sizes of effects, ranges of predictions,
  rates between 0 and 1, dates in the expected period. Look at the plots.
- **Check model assumptions** with the diagnostics the procedure gives: residual plots,
  influence, overdispersion, proportional hazards, stationarity, as the model needs.
- **Check sensitivity** when a conclusion depends on a choice (outliers removed, a cut-off,
  a reference level): rerun with the other choice and say whether the answer changes.
- For important work, when the user wants it, check the main result with an independent
  method: a second procedure (GLM and MIXED, LOGISTIC and GENMOD) or, if the user asks,
  PROC PYTHON or PROC R.

## 3. Present the results

Write for the person who asked, in plain language:

1. **The answer first**, in one or two sentences, with the key numbers and their
   uncertainty (a confidence interval, standard error or range).
2. **The evidence**: a small table or graph with the numbers that support the answer.
   Copy the numbers from the output, with sensible rounding. Never type a number you
   have not seen in the output.
3. **What was done**: data used (source, rows, period, exclusions), method and procedure,
   and important choices.
4. **Limits and checks**: assumptions, what the checks showed, what was not checked, and
   anything the user should decide.
5. **Files**: the program, the log, and the deliverables (HTML, PDF, Excel, graphs), with
   their paths, or the Studio project and flow items.

Make deliverables with ODS:

```sas
%let outdir = output;
ods graphics on / imagename="sales_trend" imagefmt=png;
ods html path="&outdir" file="report.html" style=htmlblue;
ods pdf file="&outdir/report.pdf" style=journal;
title "Monthly sales, 2024 to 2025";
proc sgplot data=work.monthly;
    series x=month y=sales / markers;
run;
proc report data=work.summary;
    column region sales growth;
    define growth / format=percent8.1;
run;
ods pdf close;
ods html close;
title;
```

Tables of results for further use go to ODS OUTPUT data sets and then to files with PROC
EXPORT or ODS EXCEL.

When the user works in Jenner Studio, the results appear in the program item's Results
tab. Tell them which flow and item to open.

Be honest about anything that went wrong: a step that needed a workaround, a procedure
option Jenner does not support (it stops with an ERROR that names it), or a check you could
not do.
