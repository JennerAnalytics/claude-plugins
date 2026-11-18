# Reaching the Studio API in each deployment

## What every deployment has in common

- One process, the **core** (`jenner studio serve`), answers HTTP. It serves the Studio page,
  the core routes, and the page bridge under `/api/*`.
- **The gate.** Every request must carry `X-Jenner-Studio-Token: <launch token>`. Without it the
  answer is 401 `{"ok":false,"error":"missing or wrong X-Jenner-Studio-Token"}`. A wrong
  `Host` header or a browser `Origin` that is not a Studio page gets 403. Only the page's own
  files and apps' frame files are served without the token.
- The core listens on 127.0.0.1 (and `::1`) unless `--host` names another address, which also
  needs `--insecure-network`.
- **The bridge needs a page.** `/api/*` requests wait for an open Studio page to answer. The
  core forgets a page that has not checked in for 60 s. With no page the answer is HTTP 200
  `{"ok":false,"error":"no Studio page is connected to this core"}` (or
  `"no Studio page with client id X is connected"`). After 30 s it is
  `"the Studio page did not answer in time"` (`/api/events` waits its `wait` plus 30 s).
- **Core routes need no page:** `/health`, `/runs`, `/run`, `/run/cancel`, `/table`,
  `/projects`, `/project`, `/project/notebook*`, `/session*`, `/files`, `/file`,
  `/output-files`, `/output-file`, `/libraries`, `/apps`, `/app/*`, `/procs`, `/license`.

## Desktop: a core you start

```bash
export JENNER_STUDIO_TOKEN=$(openssl rand -hex 24)     # 32+ characters; keep it out of argv
jenner studio serve --port 5190 --work ./studio-work   # --port 0 picks a free port
```

- It prints `jenner studio core on http://127.0.0.1:<port>` and `token: from JENNER_STUDIO_TOKEN`.
  Without the variable it makes a token and prints it. Don't repeat that line in your replies.
- `jenner studio open` does the same and opens the person's browser on a login page that
  passes the token in the URL fragment (`/#token=<t>`), which is never sent to a server.
- `serve` opens no page by itself, so no page is connected until someone opens one. To drive
  the bridge from a script, open `http://127.0.0.1:<port>/#token=<t>` in a headless browser
  and keep it open:

  ```js
  const { chromium } = require('playwright');
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1440, height: 900 } });
  await p.goto(`http://127.0.0.1:${port}/#token=${token}`);   // then keep the process alive
  ```

  Then wait until `GET /api/clients` lists a page. The viewport size sets what a screenshot
  shows.
- `jenner studio run <project> [--flow <name>] [--work <dir>]` runs a saved project's flows
  with no page and no core. It reads the run lists in `<project>/batch/`, which the
  `flow.schedule` command writes.

## Desktop: a Studio a person has open

- The desktop app writes `~/.jenner/studio/attach/attach-<port>.json` (or under
  `$JENNER_STUDIO_ATTACH_DIR`) as `{ url, port, token, pid, core }`, readable only by that
  account, while the person has turned on Tools › Options › General › "Let AI agents on this
  computer control this Studio". It is off by default, and no command turns it on: only the
  person can. The file is removed when the setting goes off or the app stops. A file whose
  `pid` is dead was left by a crash.
- `jenner studio serve` writes no attach file.
- The person's page counts as "attended", so the rules in SKILL.md › Safety apply: their Stop
  refuses your commands, and risky questions are theirs to answer.

## Databricks App

The Jenner Studio Databricks App puts each signed-in user on a Studio core of their own. The
Databricks Apps proxy signs the caller in, and Jenner checks with the workspace that the
caller is who the proxy says. A request from another browser origin is refused. A request
with no `Origin` header, as curl sends, passes.

For an agent:
- Base URL: the App URL. **Don't send `X-Jenner-Studio-Token`**: Jenner replaces it.
- Authenticate as the user with an OAuth token:
  `TOKEN=$(databricks auth token --host <workspace> | jq -r .access_token)`, then
  `-H "Authorization: Bearer $TOKEN"`. This should work. If sign-in is refused, stop and tell
  the user: show the HTTP status and the reason in the answer, never the token. Personal access
  tokens are not accepted by the Databricks Apps proxy. If the token lacks the App's scopes,
  the answer is 401 "no forwarded access token".
- Your bearer reaches the same per-user core as the person's browser tab. The bridge works
  only while that tab (or a headless page you opened with the same bearer header, for example
  Playwright `extraHTTPHeaders`) is connected. `/runs` and the other core routes work
  without a page.
- The first visit to the App may need a consent page in a browser. That is a platform step,
  so computer use is allowed there.
- `GET /healthcheck` checks that the App itself is up.
- An idle core stops after an hour (by default) unless runs are going on. The next request
  starts it again.

## Snowflake (Snowpark Container Services)

Jenner Studio for Snowflake is a Native App. `CALL <app>.core.start_studio()` creates the
caller's own Studio service. `CALL <app>.core.studio_url()` gives its address: PENDING while
Snowflake provisions it, STARTING once while it restarts with its public address.

For an agent:
- Base URL: the `studio_url()` address. Send `Authorization: Snowflake Token="<PAT>"`, a
  programmatic access token of the same Snowflake user the service belongs to. This should
  work. If sign-in is refused, stop and tell the user: show the HTTP status and the reason,
  never the token. As on Databricks, don't send `X-Jenner-Studio-Token`.
- The bridge again needs that user's Studio page open. Each new service address needs its own
  browser sign-in, so upgrade a service in place and never drop and recreate it just to load
  a new version (that gives it a new address).
- `CALL <app>.core.studio_log(200)` shows the service's log.

## The hosted Run API is a different service

The **Jenner Run API** runs programs in a sandbox (`POST /v1/run`, `/v1/run/stream`,
`/v1/quick`, `/v1/validate`, `/v1/sessions/...`) with an API key as
`Authorization: Bearer <key>`. Its OpenAPI description is at `GET /v1/openapi.json`. It has no
Studio, no projects, no flows and no page bridge. Use it to run code as a service. Use the
Studio API to operate a Studio.

## MCP

The core's `POST /mcp` serves Git tools only (`git_*`), with the same token
(`X-Jenner-Studio-Token` or `Authorization: Bearer <token>`). It has no Studio tools. Use the
HTTP API.
