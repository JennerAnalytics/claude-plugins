# SAS coding practice

Use these rules when the user's organization has none of its own. Where it has, follow it.

## Program layout

- Start each program with a header comment: purpose, inputs, outputs, author (you, on the
  user's behalf), date, and a change history if the organization keeps one.
- Then, in this order: options, libname and filename statements (or `%include` of the
  project's setup program), `%let` parameters, macro definitions, then the steps.
- One program per job. Shared macros go in their own files, included with `%include`, or in
  an autocall folder.
- Keep paths in one place: a libref, a filename, or a `%let` at the top. Never repeat a
  literal path, and never hard-code a user's home folder in a program meant to be shared.
- Use relative paths from the project folder, or a root `%let` that the user can change.

## Options worth setting

```sas
options mprint mlogic symbolgen;   /* while developing macros; drop them later */
options msglevel=i;                /* more NOTEs about indexes and merges */
options varinitchk=error;          /* stop on uninitialized variables, if the org allows */
options fmterr;                    /* a missing format is an error, not a silent default */
```

## DATA step

- Declare variables before use with LENGTH (or ATTRIB) so their type and length are what
  you meant, not what the first assignment happened to give them.
- Use KEEP= and DROP= data set options to carry only what you need.
- Use WHERE to filter on input (it can use indexes and runs earlier); use IF for conditions
  on values computed in the step.
- Sort or index before BY-group processing, and say which in a comment when it is not
  obvious. Use `by ... notsorted` only on purpose.
- MERGE with BY only when you know the relationship (one-to-one or one-to-many). Check the
  log for "repeats of BY values"; for many-to-many joins, use PROC SQL.
- Use the IN= data set option to keep or flag matched rows explicitly.
- Remember that missing numeric values sort and compare lower than any number:
  `if x < 5` is true when `x` is missing. Test with `missing(x)` or `x > .` on purpose.
- Use functions instead of hand-written logic: CATX, STRIP, COALESCE, INTCK and INTNX for
  dates, IFN and IFC, WHICHN and WHICHC, PRXMATCH and PRXCHANGE for patterns.
- Store dates as SAS date values with a date format. Never as text or as numbers like
  20251130.
- Use arrays for repeated operations on similar variables, and hash objects for lookups
  that would otherwise need a sort and a merge.
- Avoid implicit type conversion: use PUT to turn numbers into text and INPUT to turn text
  into numbers. A "values have been converted" NOTE in the log is a bug.

## PROC SQL and PROC FSQL

For new SQL that does not have to run in SAS, prefer PROC FSQL (Apache DataFusion SQL;
see "SQL: PROC SQL or PROC FSQL" in SKILL.md and
https://docs.jenneranalytics.com/language/proc-fsql/). These rules apply to both, except
`into :name`, which is PROC SQL only.

- Name columns from each table with an alias (`a.id`, `b.amount`).
- Say how you intend joins to match (`inner join`, `left join`) instead of comma joins
  with a WHERE clause.
- Use `select count(*), count(distinct key)` to check keys before a join and row counts
  after.
- Store single results in macro variables with `into :name trimmed`.
- Finish with `quit;`.

## Macros

- Write a macro only for code that runs more than once with different parameters, or that
  needs logic around steps. Plain steps are easier to read.
- Use keyword parameters with defaults (`%macro summarize(data=, var=, by=);`).
- Declare every macro variable used inside a macro with `%local`, so it cannot overwrite one
  of the caller's.
- Check parameters at the start and stop with a clear `%put ERROR:` message when one is
  missing or wrong.
- Quote values that may contain special characters (`%superq`, `%str`, `%bquote`).
- Use `%sysfunc` for functions in macro code, and `%sysevalf` for non-integer arithmetic.

## Statistics

- State the model in a comment: response, effects, distribution, link, random effects, and
  why this procedure.
- Use CLASS statements with an explicit reference level (`ref=`) and parameterization
  (`param=ref` or `param=glm`) so estimates mean what you report.
- Capture result tables with ODS OUTPUT, and work with those tables rather than reading
  numbers off the listing. `ods trace on;` shows the table names a procedure writes.
- Turn on ODS Graphics and check the diagnostic plots (residuals, influence, fit) before
  trusting a model.
- Set a seed (`seed=`) for every procedure that uses random numbers, so results can be
  repeated.
- Report effect sizes and confidence intervals, not only p-values. Adjust for multiple
  comparisons when you make many.

## Output

- Titles and footnotes that say what a table shows, and `title;` to clear them afterwards.
- Formats for presentation (`format=comma12.2`, `percent8.1`, date formats).
- Labels on variables used in reports and graphs.
- Write deliverables with ODS (HTML, PDF, RTF, EXCEL) to an output folder named in one
  place.

## Style

- Lower case code, consistent indentation (four spaces inside steps, DO groups and macros),
  one statement per line in long steps.
- End every step with `run;` (or `quit;` for interactive procedures such as SQL, DATASETS,
  OPTMODEL and IML).
- Meaningful names: `work.claims_2025` rather than `work.a`.
- Comments say why, not what.
- No dead code, no commented-out steps left behind.
