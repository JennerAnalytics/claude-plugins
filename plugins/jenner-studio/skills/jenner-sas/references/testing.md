# Testing SAS programs

Write tests for the programs you write. A test is a SAS program that runs part of the work
on small data with a known answer and stops with an ERROR when the answer is wrong. A run
with exit code 0 and a clean log is a pass.

If the project already has tests or a validation process (for example independent double
programming, or a QC program for each output), follow it instead.

## What to test

- **Derivations**: new variables, recodes, date arithmetic, flags. Build a few rows by hand,
  including the edge cases: missing values, zero, negative values, the first and last row
  of a BY group, ties, leap days, text with leading blanks or mixed case.
- **Joins and filters**: row counts before and after, no duplicated keys, nothing lost that
  should have been kept.
- **Macros**: each parameter combination that changes behaviour, and the error path when a
  parameter is wrong.
- **Statistics**: data with a known answer. Examples: a regression on data generated with
  known coefficients and no noise returns those coefficients; a mean of 1 to 10 is 5.5; a
  two-by-two table worked out by hand; a published textbook example whose answer you know.
- **Outputs**: the table has the expected columns, rows and types.

Work out each expected answer independently: by hand, from a closed-form formula, from a
published example, or by a second method. Never copy it from the program's own output,
because then the test only checks that the program gives the same answer twice. If a test
and the program disagree, check the expected answer as carefully as the program.

## Assertion macros

Put these in `tests/assert.sas` (or the project's own test helpers) and `%include` it:

```sas
%macro assert(cond, msg);
    %if %sysevalf(&cond) %then %put NOTE: PASS: &msg;
    %else %do;
        %put ERROR: FAIL: &msg;
        %abort cancel;
    %end;
%mend;

%macro assert_equal(actual, expected, msg, tol=1e-8);
    %if %sysevalf(%sysfunc(abs(%sysevalf(&actual - &expected))) <= &tol) %then
        %put NOTE: PASS: &msg (&actual);
    %else %do;
        %put ERROR: FAIL: &msg: got &actual, expected &expected;
        %abort cancel;
    %end;
%mend;

%macro assert_nobs(data, expected, msg);
    %local dsid nobs rc;
    %let dsid = %sysfunc(open(&data));
    %let nobs = %sysfunc(attrn(&dsid, nlobs));
    %let rc = %sysfunc(close(&dsid));
    %assert_equal(&nobs, &expected, &msg, tol=0)
%mend;

%macro assert_same(base, compare, msg, criterion=1e-9);
    proc compare base=&base compare=&compare criterion=&criterion noprint;
    run;
    %assert(&sysinfo = 0, &msg)
%mend;
```

`%abort cancel` stops the test program with an ERROR, so the run exits with code 2. The
runner counts a test as failed on any non-zero exit code, so a test that writes a WARNING
fails too.

## Writing a test

```sas
/* tests/test_bmi.sas: BMI derivation in programs/derive.sas */
%include "tests/assert.sas";
%include "programs/macros/derive_bmi.sas";

data input;
    input id height_cm weight_kg;
    datalines;
1 180 81
2 160 .
3 . 70
;

data expected;
    input id bmi;
    datalines;
1 25
2 .
3 .
;

%derive_bmi(in=input, out=actual)

%assert_same(expected, actual(keep=id bmi), BMI matches hand calculation)
%assert_nobs(actual, 3, no rows lost)
```

To test a model, capture the table with ODS OUTPUT and compare a value:

```sas
data known;
    do x = 1 to 20;
        y = 3 + 2 * x;
        output;
    end;
run;

ods output parameterestimates=pe;
proc reg data=known;
    model y = x;
run; quit;

proc sql noprint;
    select estimate into :slope trimmed from pe where variable = 'x';
quit;
%assert_equal(&slope, 2, slope recovered, tol=1e-9)
```

## Running the tests

Keep tests in `tests/` as `test_*.sas` (or follow the project's layout), and run them all
with the runner in this skill:

```bash
bash <this skill's folder>/scripts/run-tests.sh tests
```

It runs each test in its own `jenner` process from the project folder, prints PASS or FAIL
with the first ERROR line, and exits non-zero when any test fails.

Run the tests after every change, and before you report results to the user. A test that
fails is information: find out why before you change either the test or the program.
Never change a test's expected answer only to make it pass.
