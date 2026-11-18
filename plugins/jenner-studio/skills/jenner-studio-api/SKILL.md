---
name: jenner-studio-api
description: Operate Jenner Studio and its apps through the Studio HTTP API on desktop, Databricks or Snowflake. Build and run process flows, tasks and programs, read results, drive apps.
---

# Driving Jenner Studio through its API

Jenner Studio is a browser page talking to a Jenner core over HTTP. Everything a person can
see or do in the Studio (process flows and their items, the Project Tree, editors, task
windows, runs, results, panes, docked windows, applications) has an HTTP command or read.
Drive it with `curl` from a shell.

## Decision rules

1. **The HTTP API comes first**, on desktop, Databricks and Snowflake alike.
2. **Don't use MCP to drive the Studio.** The core's `/mcp` endpoint offers Git tools only.
3. **Use a browser or computer use for two things only:** (a) to check afterwards that what
   the API did really worked (one screenshot, or a look at the page), and (b) platform steps
   outside Jenner that have no CLI or REST route, such as a Databricks OAuth consent page or a
   first Snowflake sign-in. Never click through the Studio to do work.
4. **If the API cannot do something a person can do in the Studio, stop.** Tell the user
   exactly what is missing (the step, and the command or read you looked for), and suggest
   they report it to Jenner support. Never work around it by clicking.
5. **Work that needs no page goes to the core's own routes** (`/runs`, `/run`, `/table`,
   `/project`, `/session`, `jenner studio run`). Use the page bridge only for what lives in the
   page: flows, windows, selection, results as the Studio shows them.

## Two layers

- **Core routes** (`/health`, `/runs`, `/run`, `/table`, `/projects`, `/project`, `/session`,
  `/files`, `/output-files`, `/apps`, `/app/*`, ...). The core answers these itself, so they
  work with no Studio page open.
- **Page bridge** (`/api/*`). The core queues the request, an open Studio page picks it up,
  does the work and sends back its answer. **An `/api/*` call needs a connected Studio page.**
  With none, the answer is HTTP 200 with
  `{"ok":false,"error":"no Studio page is connected to this core"}`. A page that takes more
  than 30 s answers `{"ok":false,"error":"the Studio page did not answer in time"}`. Always check
  `ok`, not the HTTP status.

## Connect

Every request carries the core's launch token in `X-Jenner-Studio-Token`, except on a hosted
platform, where the platform signs you in and Jenner adds the token itself.
`references/deployments.md` has the details for each deployment.

| Where | Base URL | Credentials |
|---|---|---|
| Your own core: `jenner studio serve --port 5190 --work <dir>` | `http://127.0.0.1:5190` | `JENNER_STUDIO_TOKEN` you exported before the start (32+ characters), or the `token:` line it prints |
| A person's desktop Studio | `url` in `~/.jenner/studio/attach/attach-<port>.json` | that file's `token`. The file exists only while the person has turned on Tools › Options › General › "Let AI agents on this computer control this Studio" |
| Databricks App | the App URL (`https://<app>.databricksapps.com`) | `Authorization: Bearer <user OAuth token from databricks auth token>`. Should work; tell the user if sign-in is refused |
| Snowflake (Snowpark Container Services) | `CALL <app>.core.studio_url()` | `Authorization: Snowflake Token="<PAT>"`. Should work; tell the user if sign-in is refused |

```bash
B=http://127.0.0.1:5190
H="X-Jenner-Studio-Token: $JENNER_STUDIO_TOKEN"        # hosted: H="Authorization: ..."
api() { curl -s -X POST "$B/api/command" -H "$H" -H 'content-type: application/json' -d "$1"; }
get() { curl -s -H "$H" "$B$1"; }
get /health                     # which features this core has: runs, cancel, kernel, agentNames...
get /api/clients                # {"latest":"page-…","clients":[{client,seenMs}]}; empty = no page
```

Keep the token in a variable or a file. Never echo it, and never paste it into your replies.

**When no page is open**, either do the work through the core routes or open a page:
- On your own core, open `http://127.0.0.1:<port>/#token=<token>` in a headless browser just to
  keep it connected (Playwright: `page.goto(...)`, then wait), then do everything else with curl.
- On a person's Studio or a hosted one, the page is the person's browser tab. Wait until
  `/api/clients` lists a page.
- With several pages, add `?client=<id>` to a read (or `"client"` in a command body).
  Otherwise the newest page answers.

## The core loop

1. **Learn the commands**: `get /api/commands` gives every command with `arg`, `params` and
   `what`, about 430 of them, plus each open app's commands. It is the authoritative list.
   `references/commands.md` groups them.
2. **Look**:
   - `get /api/describe` is plain text: the project, the open windows, and each flow item as
     `name [kind, id …, at x,y, status]`. It is the cheapest way to find ids.
   - `get /api/state` is the whole page state as JSON (about 1 MB). The useful keys:
     `project.flows[]` (`nodes` with `id,type,label,position{x,y},ref,dependsOn`; `edges` with
     `from,to,kind`; `canvas`), `lastAdded.ids`, `itemStatus`, `flowRun`, `ask`, `dialog`,
     `tabs`, `panes`, `windows`, `openProjects`. Add `?project=<id|name>` to read another open project.
   - `get '/api/ui/snapshot?interactive=true'` lists the Studio's own controls as `ref`, `role`,
     `name`, `box`, `testId`, plus an outline in `text`. Add `?within=<ref>` to read one window.
     Flow items have the `testId` `rf__node-<id>` with their box on screen. Links have
     `rf__edge-<kind>:<from>-><to>`.
   - `get /api/menus` gives the menu bar, with `enabled` and `why` for each entry.
   - The positions in `state()` are the flow file's. The canvas may draw something else: with
     Auto Arrange on, and for any node at exactly (0,0), which it treats as never placed. To
     check what a person sees, read the `rf__node-<id>` boxes. Don't move a node to (0,0).
3. **Act**: `api '{"command":"…","arg":"…","params":{…},"agent":"<your name>"}'`. The answer is
   `{"id":n,"ok":true,"result":{handled,done,pending,refused,status,value?,work?,otherAgents?}}`.
   - `refused` not null: nothing happened, and it says why. Treat it as a failure.
   - `pending` not null: work was started (a run), a question is waiting (`state().ask`), or a
     file chooser opened. If `work` is set, wait with
     `{"command":"app.wait","params":{"work":"<id>"}}`.
   - `handled:false`: no such command. Check the name in `/api/commands`.
   - `done:true` only when both are null. Never parse the English in `status`.
4. **Wait** with `get '/api/events?since=<seq>&wait=20000'`, which returns
   `{seq, events:[{kind: status|state|dialog|ask|run|flowRun, …}]}` as soon as something
   changes. Start with `since=0` and send back the `seq` it gives. Or poll
   `state().itemStatus[<id>]` (`notRun|running|ok|warning|error`) and `state().flowRun.active`.
5. **Read results as data**:
   - `get /api/results` gives one line per item that ran, with status, ERROR and WARNING
     counts and the tables it wrote.
   - `get '/api/results?item=<id>'` gives one item in full: code, log, `errors`, `warnings`,
     listing, HTML, `tables[{title,columns,rows}]`, `outputs`, `written`. It is an error until
     the item has run.
   - `POST /table {"project":"<state().openProjects[].coreName>","libref":"WORK","table":"X"}`
     reads a table's rows, with no page needed.
6. **Verify once**: `curl -fo shot.png -H "$H" "$B/api/screenshot?format=png"` (add
   `&selector=<css>` for one element, `&app=<id>` for an app), then read the PNG. Use it for
   layout and visibility. Check values from data, never from pixels.

## Work with no page

- `POST /runs {"id":"r1","project":"p","code":"…"}` answers 202 at once. Then
  `GET /runs/r1?wait=20000` gives `{state: queued|running|done, result}`, where `result` is
  `{ok, exit, log, listing, html, ms, queued_ms, …}`. Each poll waits 20 s at most. Use this,
  not `POST /run`, for anything long: a proxy may cut a request off at 300 s.
- `POST /run/cancel {"id":"r1"}`, `GET /session?project=p`, `POST /session/end {"project":"p"}`.
  Runs of one project share a session (WORK, macros, librefs) and take turns.
- `GET /projects`, `GET /project?name=p` (all of a saved project's files as text),
  `POST /project` (write one).
- `jenner studio run <project> [--flow <name>] --work <dir>` runs saved flows from a shell.
  It needs the run lists that `flow.schedule` writes (`<project>/batch/`): send that command
  once and save the project.

## Safety and etiquette

- **Name yourself.** Send the same `"agent":"<name>"` with every command. The person sees it
  in the banner and under Activity, and `GET /api/log` lists what you sent. If another agent
  has acted in the last 30 s, the answer carries `otherAgents`. One agent per page: start your
  own core when you can.
- **A person at the page is in charge.** While someone uses the page, their Stop agent refuses
  every command until they press Resume (reads still work). Questions that could lose work are
  theirs: the page strips `confirm`, `discard`, `replace` and `running` (when true) and `save`
  (when false) from your params, so the command asks them instead, and `message.answer` (other
  than `cancel`) and `ui.*` are refused while that question is open. Wait on `/api/events` for
  `ask` to close.
- On a headless page you can skip a question by sending `confirm: true` (or `replace`,
  `discard`, `running`). Do that only for what the user asked you to delete or replace.
- The token runs any program as the person. Never print it, never put it in a URL other than
  the `#token=` fragment of a page you open, and never send it anywhere but the core.

## Applications

An app is a folder with `jenner-app.json`, a page and `programs/`. Each one ships
`skill/SKILL.md`, which tells an agent how to drive it.
- List apps: `{"command":"app.list"}`. `value.apps[].commands` names each app's commands.
- Read an app's skill before driving it: `GET /app/file?app=<id>&path=skill/SKILL.md`.
- Open an app: `{"command":"app.open","arg":"<id>","params":{"instance":"<name>","create":true}}`.
  The answer comes when the app is ready. With no instance, the app shows its start screen.
- Call the app's own commands: `{"command":"app.<id>.<name>","params":{…}}`. The page checks
  params against the app's schema, and `value` is what the command returned.
- Look at an app: `GET /api/app/state?app=<id>`, `GET /api/app/snapshot?app=<id>` (controls
  with refs and table cells), `GET /api/app/logs?app=<id>`,
  `GET /api/screenshot?app=<id>&format=png`.
- Drive an app's controls only when it has no command for the step: `app.click`, `app.type`,
  `app.select` and `app.wait` take a `ref` from the snapshot.
- An app's runs: `{"command":"app.runs","arg":"<id>"}` and
  `GET /api/results?app=<id>`. Name an instance with
  `project=instance:<name>`.

## References

- `references/deployments.md`: desktop, the attach file, Databricks App, Snowflake, and the
  hosted Run API (a different service).
- `references/endpoints.md`: every `/api/*` read, the core routes, and their shapes.
- `references/commands.md`: the command catalogue, grouped (flow, nodes, panes, windows,
  projects, programs, tasks, data, results, apps).
- `references/recipes.md`: build a flow, run it, read the results and layout, verify;
  questions; several projects.
- The live `GET /api/commands` is the authoritative list of commands, their arguments and
  their params. Read it before you send a command you have not used.
