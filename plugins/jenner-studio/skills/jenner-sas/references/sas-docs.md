# Reading the SAS documentation

When you work on something complex, or are not sure of a procedure's syntax, options,
defaults or output tables, read the SAS documentation. Jenner follows it, so the SAS
documentation describes what Jenner does, apart from the limits in `references/procs.md`.

You can read the documentation only if this session has internet access and the user
allows it. Without access, rely on what you know, and say so when a detail matters.

## Use the content API, not the web pages

documentation.sas.com is a JavaScript application. Fetching a page URL directly returns the
application shell, not the text, so it looks as if the page is empty or needs a sign-in.
Read the text through the JSON content API that the application itself calls, with `curl`:

```
https://documentation.sas.com/api/collections/pgmsascdc/9.4_3.5/docsets/<docset>/content/<page>?locale=en
```

```bash
mkdir -p /tmp/sas-docs
curl -s 'https://documentation.sas.com/api/collections/pgmsascdc/9.4_3.5/docsets/statug/content/statug_glmselect_toc.htm?locale=en' \
    -o /tmp/sas-docs/glmselect_toc.htm
grep -o 'href="[^"]*"' /tmp/sas-docs/glmselect_toc.htm | head
```

- The version must be a real release, such as `9.4_3.5`. `latest` returns 404.
- A missing page returns 404 with an empty body.
- The pages are HTML. Remove the tags before you search for a sentence, because markup
  often splits it.
- Save pages you fetch under `/tmp` (or the project's scratch folder), not in the project.

## Docsets

| Docset | Covers |
|---|---|
| `proc` | Base SAS procedures (SORT, MEANS, FREQ, REPORT, TABULATE, TRANSPOSE, ...) |
| `sqlproc` | PROC SQL |
| `statug` | SAS/STAT procedures |
| `etsug` | SAS/ETS: time series and econometrics |
| `qcug` | SAS/QC: quality control |
| `grstatproc` | ODS Graphics procedures (SGPLOT, SGPANEL, SGSCATTER, SGMAP, ...) |
| `odsug` | ODS destinations and ODS OUTPUT |
| `lefunctionsref` | Functions and CALL routines |
| `leforinforref` | Formats and informats |
| `lestmtsref` | DATA step and global statements |
| `lrcon` | Language concepts (DATA step processing, missing values, BY groups) |
| `mcrolref` | The macro language |
| `imlug` | SAS/IML |
| `ormpug` | OPTMODEL and the optimization solvers |

## Finding a page

- SAS/STAT, SAS/ETS and SAS/QC procedures have a contents page named
  `<docset>_<proc>_toc.htm`, for example `statug_phreg_toc.htm` or `etsug_esm_toc.htm`.
  Fetch it and follow its links to the syntax, details and examples pages
  (`statug_phreg_syntax01.htm`, ...).
- For the other docsets, start from `titlepage.htm` and follow the links. Their page names
  are opaque ids (such as `p0abc123.htm`), so search the link text for the topic.
- The "Examples" pages contain complete programs with known output. They make good test
  cases (`references/testing.md`).

Use what you read to write correct code. Don't copy long passages of the documentation into
the user's files. Cite the page instead.
