---
name: jenner-sas
description: Write, test, run, check and present SAS-language programs (.sas or .jenner files) on Jenner, the SAS-compatible engine, from the jenner command line or through a Jenner Studio running on this computer. Use for any SAS work - DATA steps, PROC SQL, macros, statistics, forecasting, machine learning, graphs and reports - and whenever the user mentions SAS, Jenner, a .sas or .jenner file, a PROC, or Jenner Studio.
---

# SAS-language work on Jenner

Jenner runs SAS-language programs: the DATA step, the macro language, PROC SQL, ODS, and
the 360+ procedures listed below. It needs no SAS licence. You write ordinary SAS code and
run it with the `jenner` program on this computer, or inside the user's Jenner Studio.

**Use your SAS knowledge.** Every procedure in the list below is implemented, with the
syntax, options and output tables the SAS 9.4 and SAS Viya documentation describe. Don't
limit yourself to Base SAS, and don't fall back to Python or R for work a listed procedure
does. If you know how to do something in SAS, do it that way here.

## Ground rules

1. **The user's and their organization's standards come first.** Before writing code, look
   for them and follow them over anything in this skill. See "Follow the user's standards".
2. **Write modern SAS.** Use the current procedure for each task, not the legacy one: SGPLOT
   rather than GPLOT, GLMSELECT rather than stepwise REG, MIXED rather than VARCOMP, ESM
   rather than FORECAST, OPTMODEL rather than LP. `references/choosing-procs.md` has the
   full table.
3. **Test what you write.** Every program that computes something worth reporting gets a
   test with a known answer. See `references/testing.md`.
4. **Run it, read the log, check the results.** Never report a number you have not seen in
   real output. See `references/validating-and-presenting.md`.
5. **Look things up when the work is complex.** For an option you are not sure of, or a
   procedure you rarely use, read the SAS documentation through its API. See
   `references/sas-docs.md`.

## Follow the user's standards

Look before you write, and match what you find:

- `CLAUDE.md`, `AGENTS.md`, `README`, `CONTRIBUTING`, a `docs/` or `standards/` folder, a
  programming guide, a validation SOP, or a code template in the project or its parent
  folders.
- The existing programs in the project. Copy their header block, naming (data sets,
  variables, macros, librefs, files), indentation, comment style, folder layout and how they
  assign libraries (an `autoexec.sas`, a setup program, `%include` of common macros).
- Shared macro libraries and formats the project already has. Use them rather than writing
  new ones.
- Rules the user states in the conversation.

Where the organization has a rule, follow it even if this skill says otherwise. Where it has
none, use `references/coding-practice.md`. If two of the organization's sources disagree,
ask the user which one applies.

## Running programs with the jenner command line

```bash
jenner program.sas                                  # writes program.log and program.lst beside it
jenner program.sas -log out/program.log -print out/program.lst
jenner program.sas --emit-diagnostics=out/diag.json # errors and warnings as JSON
jenner program.sas --work work/                     # keep WORK between runs
jenner -DMYLIB=./data program.sas                   # assign a libref
jenner --help                                       # every option
```

Programs may be named `.sas` or `.jenner`. Both are the same language. Use whichever the
project already uses, and `.sas` in a new project.

**Exit code:** 0 for a run with no ERROR or WARNING, 1 when the worst message was a
WARNING, 2 when any step wrote an ERROR. Exit code 0 does not mean the NOTEs are clean,
so always read the log too. `scripts/run.sh` in this
skill runs a program and prints the exit code, the ERROR and WARNING lines, and the log
NOTEs that usually mean a bug. Use it for every run:

```bash
bash <this skill's folder>/scripts/run.sh program.sas [out-dir]
```

A procedure Jenner does not have stops with `ERROR: Procedure X not found.`, and an option
it does not support should stop the step with an ERROR naming the option. If results look
wrong with no message at all, Jenner may differ from SAS there. Cut the program down to the
smallest example that shows the difference, tell the user, work around it if you can, and
suggest they report it to Jenner support.

Other useful commands: `jenner studio procs` (the procedures of the installed build, as
JSON, with any limits), `jenner deps` (check the Python and R back ends some procedures
use), `jenner doctor`.

## Working with Jenner Studio on this computer

Jenner Studio is the desktop workspace for Jenner: projects, process flows, programs,
tasks, results and apps. When the user has it open, they usually want to see your work
there.

1. Check whether Studio is open and lets agents in: look for
   `~/.jenner/studio/attach/attach-*.json`. It exists only while Studio is running with
   **Tools › Options › General › "Let AI agents on this computer control this Studio"**
   turned on. If the user wants you to work in Studio and the file is missing, ask them to
   turn that setting on. Only they can.
2. Drive Studio with the **jenner-studio-api** skill in this plugin. Read it before the first
   call. In short: read `url` and `token` from the attach file, send the token in the
   `X-Jenner-Studio-Token` header, never print the token, and name yourself with `"agent"` in
   every command.
3. Put each program in the user's Studio project as a program item in a process flow,
   so they can see it, rerun it and keep it. Run it from Studio and read the log, tables and
   graphs back through the API (`/api/results?item=<id>`), then apply the same checks as
   for a command-line run.
4. For a quick calculation the user does not need to keep, `POST /runs` runs code in the
   project's session without adding anything to the flow.
5. Use the command line when Studio is not open, when the user asks for files only, or for
   tests and batch work. `jenner studio run <project> --flow <name>` runs a saved flow from
   the shell.

Programs you write work the same way in both places. Keep them as `.sas` files in the
project folder, so they live in version control as well as in Studio.

## How to do a piece of analysis

1. **Understand the task and the data.** Find the data. Run PROC CONTENTS, print a few rows,
   and run PROC MEANS (N, NMISS, MIN, MAX) and PROC FREQ on the key variables before you
   model anything. Note missing values, odd codes, duplicates and units.
2. **Find the standards** (above) and the procedures that fit (`references/choosing-procs.md`).
   Read the SAS documentation for anything you are not certain of.
3. **Write the program** in small steps: one DATA step or PROC at a time, each one checked
   before the next. Parameters go in `%let` statements at the top or in macro parameters,
   never repeated literals.
4. **Write the tests** (`references/testing.md`) and run them.
5. **Run the program, read the whole log**, fix every ERROR, every WARNING and every
   suspicious NOTE, and run it again until it is clean.
6. **Check the results** with independent cross-checks (`references/validating-and-presenting.md`).
7. **Present the results**: answer first, then the evidence, limits and files. Use the
   numbers from the output, not the numbers you expected.

## Procedures available in Jenner

Every procedure below runs on Jenner with its SAS syntax. Write code with them as you would
in SAS. Where a procedure has limits, `references/procs.md` names them, and a step that uses
an unsupported option stops with an ERROR that says so. The list was taken from
`jenner studio procs`; run that command to see the list for the installed version.

<!-- BEGIN GENERATED PROC LIST (scripts/update-procs.py) -->
366 procedures:

ACCEPTSAMP, ACECLUS, ADAPTIVEREG, AGGREGATION, AI, ANOM, ANOVA, APPEND, ARIMA, ASSESS,
ASSESSBIAS, ASSIGN, ASTORE, AUTOREG, BCHOICE, BGLIMM, BNET, BOM, BOXPLOT, CALIS, CANCORR,
CANDISC, CAPABILITY, CARIMA, CAS, CASUTIL, CATALOG, CATMOD, CAUSALMED, CAUSALTRT, CCDM,
CCOPULA, CESM, CHART, CIMPORT, CLP, CLUSTER, CLUSTERVIZ, CNTSELECT, COMPARE, COMPILE,
COMPUTAB, CONTENTS, COPULA, COPY, CORR, CORRESP, COUNTREG, CPANEL, CPM, CPORT, CQLIM,
CSPADE, CSPATIALREG, CSSM, CUSUM, DATASETS, DATEKEYS, DEEPCAUSAL, DEEPPRICE, DELETE,
DISCRIM, DISTANCE, DLMZEXPORT, DLMZSCORE, DLMZTRAIN, DQMATCH, DQSCHEME, DTABLEVIZ, DTREE,
DYNAMICLINEAR, DYNBNET, ECM, ENTROPY, ESM, EVIVIZ, EXPAND, EXPLODE, EXPORT, FACTEX,
FACTMAC, FACTOR, FASTCLUS, FASTKNN, FCMP, FINPRICE, FISHBONE, FISM, FITTEDQNET, FMM,
FORECAST, FOREST, FORMAT, FPCA, FPCASCORE, FREQ, FRONTIER, FSQL, G3D, G3GRID, GA, GAM,
GAMPL, GANNO, GANTT, GATEWAY, GBARLINE, GCHART, GCONTOUR, GEE, GENMOD, GENSELECT, GEOCODE,
GINSIDE, GLIMMIX, GLM, GLMMOD, GLMPOWER, GLMSELECT, GMAP, GMM, GPCLASS, GPLOT, GPREG,
GPROJECT, GQL, GRADAR, GRADBOOST, GREDUCE, GREMOVE, GREPLAY, GSLIDE, GTILE, GVARCLUS,
HADOOP, HMM, HP4SCORE, HPCANDISC, HPCDM, HPCLUS, HPCOPULA, HPCOUNTREG, HPEXPORT, HPFMM,
HPFOREST, HPGENSELECT, HPLMIXED, HPLOGISTIC, HPMIXED, HPNEURAL, HPNLMOD, HPPANEL, HPPLS,
HPPRINCOMP, HPQLIM, HPQUANTSELECT, HPREG, HPRISK, HPSAMPLE, HPSEVERITY, HPSPLIT, HPSVM,
HTTP, ICA, ICLIFETEST, ICPHREG, IML, IMPORT, INBREED, INTPOINT, IRT, ISHIKAWA, JSON,
KCLUS, KDE, KPCA, KRIGE2D, LATTICE, LIFEREG, LIFETEST, LIGHTGRADBOOST, LIME, LINKS,
LOADIMAGES, LOAN, LOESS, LOGISTIC, LOGSELECT, LP, MACONTROL, MAPIMPORT, MAPVIZ, MATCHA,
MBANALYSIS, MBC, MCMC, MDS, MEANS, MI, MIANALYZE, MIXED, MKTATTRIBUTION, MODECLUS, MODEL,
MTLEARN, MULTTEST, MVPDIAGNOSE, MVPMODEL, MVPMONITOR, MWPCA, NESTED, NETDRAW, NETFLOW,
NETVIZ, NETWORK, NLIN, NLMIXED, NLP, NMF, NNET, NOMINALDR, NPAR1WAY, ODSLIST, ODSTABLE,
ODSTEXT, OPTBINNING, OPTEX, OPTGRAPH, OPTIONS, OPTLOAD, OPTLP, OPTLSO, OPTMILP, OPTMODEL,
OPTNET, OPTQP, OPTSAVE, ORTHOREG, PANEL, PARETO, PARTIALDEPEND, PARTITION, PATHING, PCA,
PDLREG, PHREG, PLAN, PLM, PLOT, PLS, PM, POWER, PREFIXSPAN, PRINCOMP, PRINQUAL, PRINT,
PRINTTO, PROBIT, PRODUCT_STATUS, PSMATCH, PWENCODE, PYTHON, QLIM, QUANTLIFE, QUANTREG,
QUANTSELECT, R, RANK, RAREEVENTS, RECASSESS, RECENGINE, REG, REGISTERMODEL, REGSELECT,
RELIABILITY, REPORT, RISK, RMSTREG, ROBUSTREG, RPCA, RSREG, RULEVIZ, S3, SAVEIMAGES,
SCATTERVIZ, SCORE, SEMISUPLEARN, SEQDESIGN, SEQMC, SEQTEST, SEVERITY, SEVSELECT, SGDESIGN,
SGMAP, SGPANEL, SGPIE, SGPLOT, SGRENDER, SGSCATTER, SHAPLEY, SHEWHART, SIM2D, SIMILARITY,
SIMLIN, SIMNORMAL, SMC, SMOTE, SORT, SPARSEML, SPATIALREG, SPECTRA, SPLATVIZ, SPP, SQL,
SSM, STANDARD, STATESPACE, STATVIZ, STDIZE, STDRATE, STEPDISC, STREAM, SUMMARY,
SURVEYFREQ, SURVEYIMPUTE, SURVEYLOGISTIC, SURVEYMEANS, SURVEYPHREG, SURVEYREG,
SURVEYSELECT, SVDD, SVMACHINE, SYSLIN, TABULARGAN, TABULATE, TEMPLATE, TEXTMINE, TIMEDATA,
TIMEID, TIMEPLOT, TIMESERIES, TMSCORE, TPSPLINE, TRANS, TRANSPOSE, TRANSREG, TRANTAB,
TREE, TREESPLIT, TREEVIZ, TSCSREG, TSINFO, TSMODEL, TSNE, TTEST, UCM, UNIVARIATE, VARCLUS,
VARCOMP, VARIOGRAM, VARMAX, VARREDUCE, X11, X12, X13, XSL

With limits (see `references/procs.md`): CANCORR, HPNLMOD, HPQUANTSELECT, LATTICE,
RMSTREG, S3, SURVEYIMPUTE, TIMEDATA.

Not available in this release (see `references/procs.md`): FEDSQL.
<!-- END GENERATED PROC LIST -->

Procedures from SAS Viya (for example REGSELECT, LOGSELECT, GENSELECT, TREESPLIT,
GRADBOOST, FOREST, PCA, KCLUS) run on ordinary SAS data sets here. They need no CAS
session, so you can point `data=` at a WORK or LIBNAME table. PROC PYTHON and PROC R run
code in the user's own Python or R from a SAS program.

## SQL: PROC SQL or PROC FSQL

Jenner has two SQL procedures. Both read the same data sets, files and databases.

- **PROC SQL** runs SAS SQL with SAS rules (SAS missing values, SAS functions and
  formats, data set options in FROM, remerged summary statistics). Use it when the code
  must also run in SAS, when it relies on SAS rules, or when you change an existing program
  that uses it.
- **PROC FSQL** is Jenner's own SQL procedure. It runs the SQL dialect of Apache
  DataFusion, with standard SQL rules (NULL rather than SAS missing values), common table
  expressions, window functions, and EXPLAIN. One query can join Jenner data sets, Parquet,
  CSV and Avro files, database tables and cloud storage (`s3://`, `gs://`, `azure://`).
  Use it for new SQL when backward compatibility with SAS is not required. It improves on
  PROC SQL for cross-source joins, large database tables and modern analytical SQL.
- **PROC FEDSQL** is not available in Jenner. Use PROC FSQL instead: it does the same job,
  one query over several sources, and more.

```sas
proc fsql;
    create table work.top2 as
    with ranked as (
        select sex, name, weight,
               rank() over (partition by sex order by weight desc) as r
        from sashelp.class
    )
    select sex, name, weight from ranked where r <= 2;
quit;
```

FSQL uses DataFusion's functions and types, not SAS's, so SAS functions such as PUT,
INPUT and INTCK are not available in it, and comparisons with NULL follow SQL rules. Read
these pages before you write FSQL or move a query from PROC SQL to PROC FSQL:

- PROC FSQL reference: https://docs.jenneranalytics.com/language/proc-fsql/
- PROC SQL compared with PROC FSQL, and the changes needed to move a query:
  https://docs.jenneranalytics.com/data-access/sql-vs-fsql/

If the user's organization requires SAS-compatible code, use PROC SQL.

## Getting data: LIBNAME engines and connectors

Read data through a LIBNAME, as a SAS program would, not with ad hoc downloads, `curl` or
a Python script. The data then arrives as SAS tables in one run, and the program can be run
again by anyone.

- **Databases:** LIBNAME engines for PostgreSQL, MySQL, SQL Server, Oracle, DB2, SQLite,
  DuckDB, Snowflake, Databricks, BigQuery, Redshift, ClickHouse and ODBC, with SQL
  pass-through. Keep credentials out of programs.
- **Files:** CSV, Excel, Parquet and JSON through PROC IMPORT, LIBNAME engines and
  PROC FSQL.
- **Public data, built in** (the SAS/ETS-style SASE engines; most need no key):

| Engine | Source |
|---|---|
| `sasenoaa` | NOAA severe weather (NEXRAD hail, tornado vortex and storm-cell records) |
| `sasefred` | FRED economic time series (Federal Reserve Bank of St. Louis) |
| `sasebls` | U.S. Bureau of Labor Statistics: prices, employment, wages |
| `sasebea` | U.S. Bureau of Economic Analysis: national and regional accounts |
| `saseuscb` | U.S. Census Bureau economic indicators |
| `saseoecd` | OECD statistics |
| `sasewbgo` | World Bank open data |
| `saseeod` | EODHD securities market data |

For example, NEXRAD hail signatures for two days:

```sas
libname hail sasenoaa noaaset=nx3hail range='20240501:20240502';
data work.hail;
    set hail.nx3hail;
run;
libname hail clear;
```

Each engine's options, tables and columns are on its page under
https://docs.jenneranalytics.com/data-access/ (for example `/data-access/noaa/`). Read the
page before you use an engine for the first time.

## Also supported

The DATA step (arrays, hash objects, BY-group processing, MERGE, SET, UPDATE, MODIFY,
INFILE/INPUT, FILE/PUT), the macro language (`%macro`, `%let`, `%if`, `%do`, `%sysfunc`,
`CALL SYMPUTX`, `SYMGET`), SAS functions, formats and informats, LIBNAME and FILENAME,
ODS (LISTING, HTML, PDF, RTF, EXCEL, OUTPUT, GRAPHICS, TRACE), and the SASHELP sample data
sets (CLASS, CARS, HEART, AIR, and the others).

Some SASHELP tables in Jenner are smaller synthetic versions of the SAS ones. HEART, for
example, has 50 made-up rows, not the 5,209 rows of the real Framingham data. Run PROC
CONTENTS (look at the label and the number of observations) before you analyze one, and
never present results from synthetic sample data as real findings. Use the user's own data
for real work.

## References in this skill

- `references/choosing-procs.md`: the preferred procedure for each kind of task, and the
  legacy procedures to avoid.
- `references/coding-practice.md`: how to write clear, safe SAS when the organization has
  no rule of its own.
- `references/testing.md`: test programs with known answers, assertion macros, and a runner.
- `references/validating-and-presenting.md`: reading the log, cross-checks, and how to
  report results.
- `references/sas-docs.md`: reading documentation.sas.com through its API.
- `references/procs.md`: every procedure with its status and known limits.
- `scripts/run.sh`: run one program and summarize its log.
- `scripts/run-tests.sh`: run every test program in a folder.
- The Jenner documentation: https://docs.jenneranalytics.com
