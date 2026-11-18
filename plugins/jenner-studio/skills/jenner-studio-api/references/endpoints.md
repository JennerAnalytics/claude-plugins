# Endpoints and shapes

## Page bridge (`/api/*`, needs a connected page)

The core passes these to the open Studio page, which answers them. Every answer is
`{"id":n,"ok":true,"result":…}`, or `{"ok":false,"error":"…"}` (also with HTTP 200).

| Request | Query or body | Result |
|---|---|---|
| `GET /api/clients` | | `{ok, latest, clients:[{client, seenMs}]}`: pages seen in the last 60 s |
| `GET /api/commands` | | `[{command, arg?, params?, what}]`, sorted; open apps' commands included |
| `POST /api/command` | `{command, arg?, params?, project?, agent?, client?}` | `{handled, done, pending, refused, status, value?, work?, otherAgents?}` |
| `GET /api/describe` | `project?` | plain text: project, windows, flow items `name [kind, id, at x,y, status]`, open apps |
| `GET /api/state` | `project?` | the page state (about 1 MB) |
| `GET /api/status` | `project?` | the status bar's last message |
| `GET /api/results` | `item?`, `app?`, `project?` | no `item`: one line per item that ran. With `item`: code, log, errors, warnings, listing, html, tables, outputs, written |
| `GET /api/screenshot` | `selector?`, `app?`, `project?`, `format=png?` | a PNG data URL plus `drawnBy` (`page`, `frame`, `devtools`). With `format=png`: the image itself, `X-Jenner-Drawn-By` header, and 502 JSON when there is no picture |
| `GET /api/ui/snapshot` | `within?`, `interactive=true?` | `{title, size, nodes:[{ref, role, name, box, state, enabled, testId, …}], text}` |
| `GET /api/menus` | | the menu bar tree `{id, label, command, arg, enabled, why, checked, items}`, then `tabmenu.*` |
| `GET /api/events` | `since`, `wait` (ms, 20000 at most) | `{seq, events:[{seq, at, kind, …}], missed?, reset?}` |
| `GET /api/log` | | `{attended, paused, actions:[{seq, at, agent?, command, arg, params, outcome, why?}]}` |
| `GET /api/app/snapshot` | `app` (required), `project?` | an app's controls with refs, `cells`, `prerequisites`, `text` |
| `GET /api/app/logs` | `app`, `project?` | an app's console, errors and commands |
| `GET /api/app/state` | `app`, `project?` | what the app's `state()` provider returns |

- `client=<id>` on any of them picks a page. Without it the newest page answers.
- Missing `app` on `/api/app/*` is 400 `app is required: ?app=<application id>`. Any other
  `/api/...` path is 404 `unknown api route`.
- Event kinds: `status {text}`, `state {keys}`, `dialog`/`ask {opened|closed}`,
  `run {item, status}`, `flowRun {active, ok?, failed?}`. Changes to `state()` are tracked only
  after an agent's first `events` call, so start with `since=0`. The page keeps the last 1000.

## Useful `state()` keys

| Key | What |
|---|---|
| `project.name`, `project.dirty` | the project in front |
| `project.flows[]` | `{id, label, nodes[], edges[], canvas{zoom, grid, autoArrange, background}, parallel?}` |
| `…nodes[]` | `{id, type: program/task/query/data/result/note/link, label, position{x,y}, ref, dependsOn?, attachedTo?, size?, condition?, programInputs?}` |
| `…edges[]` | `{from, to, kind: data/link, label?}`. `data` is what an item reads or writes; `link` is a manual run-order link |
| `currentFlowId`, `selectedId`, `selectedIds`, `activeDataId` | what the flow shows and what is selected |
| `lastAdded` | `{command, ids}`: the items the last add made. Use this, not labels: a taken label gets " (2)" |
| `itemStatus` | `{<id>: notRun/running/ok/warning/error}` |
| `flowRun` | `{active, ids, done, ok, failed?}` |
| `ask` | the question waiting (`id`, `buttons`, `details`); answer with `message.answer yes/no/ok/cancel` |
| `dialog`, `fileDialog`, `confirm`, `popupMenu`, `itemMenu` | the window, file dialog, Delete Items list and pop-up on show |
| `tabs`, `workspace`, `panes`, `secondItem` | workspace tabs, and which pane holds what |
| `windows`, `zoom`, `layoutMode`, `theme` | docked windows, flow zoom, `file` or `auto` layout |
| `openProjects[]` | each open project: `id, name, coreName, front, dirty, running, tabs, flows` |
| `session` | `GET /session` for the project in front |
| `agent` | `{attended, paused, recent, …}` |
| `apps` | `open`, `instances`, `menu` |

Positions in `flows[].nodes[].position` are what the flow file holds. With Auto Arrange on
(`canvas.autoArrange`) or `layoutMode: "auto"`, the canvas draws a computed layout that is
**not** written back. Send `flow.arrange` to write a layout into the positions, or read the
drawn boxes from `/api/ui/snapshot` (`testId: rf__node-<id>`).

## Core routes (no page needed)

All need the token, except on a hosted platform, where the platform sign-in stands in for it.

| Route | Body or query | Answer |
|---|---|---|
| `GET /health` | | `{ok, jenner, version, cancel, kernel, runs, branches, keep, agentNames, outputFiles, claims, projectOutput, activeRuns, git, …}`: the feature flags |
| `POST /runs` | `{id, code, project?, style?, formats?, app?, branch?, item?}` | 202 `{ok, id}`. 409 if that id is under way or kept |
| `GET /runs/<id>?wait=<ms>` | | `{ok, id, state: queued/running/done, elapsedMs, result?}`. `wait` is capped at 20 s. 404 for an unknown id. A result is kept for 10 min after the run ends, and 5 min after it is collected |
| `POST /run` | as `/runs`, `id` optional | waits for the run and returns `{ok, exit, log, listing, html, ms, queued_ms, style, files?, pages?, cancelled?, sessionEnded?}` |
| `POST /run/cancel` | `{id}` or `{project}` | `{ok, result:{…, cancelled:true}}`, or 404 |
| `POST /table` | `{project, libref, table, limit? (500, 5000 at most), offset?, formatted?}` | `{ok, columns:[{name, type, length, format, label}], rows, total}` |
| `GET /session?project=` | | `{ok, state: none/idle/running, rss, live, started}` |
| `POST /session/end`, `/session/setup`, `/session/keep`, `/session/join` | `{project, …}` | end, set up, keep or join a project's session |
| `GET /projects` | | `{ok, root, projects:[{name, modified}]}` |
| `GET /project?name=` | | `{ok, name, files:{path: text}}`: the whole saved project |
| `POST /project` | the same shape | writes a project |
| `POST /project/output` | `{project, table, libref?, file?}` | saves a table into the project as Parquet |
| `GET /files?project=`, `POST /file {project, name, text}` | | the project's files area |
| `GET /output-files?project=`, `GET /output-file?project=&name=[&encoding=base64/raw]` | | files programs wrote |
| `GET /apps`, `GET /app/files?app=`, `GET /app/file?app=&path=`, `POST /app/file {app, path, text}`, `POST /app/new`, `POST /app/validate` | | applications. `/app/file` returns `{ok, result:{app, path, text}}` |
| `GET /procs` | | the PROC inventory (`blocked` marks a PROC the licence refuses) |

`project` on the core routes is the project's `coreName` (`state().openProjects[].coreName`).
A project never saved goes by its name plus a random tag, such as `AgentDemo-bcf642`. A saved
project goes by the name it was saved under, fixed when it opens: a Save As does not move it
once its session has started. Read `coreName` instead of guessing. An app instance is
`instance:<name>`.

## The saved project on disk

`<projects>/<name>/jenner-project.json` (`schema: jenner-studio/project/0`, `flows[{path,
label, id}]`) and `flows/<name>.flow.json` (`schema: jenner-studio/flow/0`, with the same `nodes`
and `edges` as `state()`), plus `programs/*.sas` and `notes/*.md`. `GET /project?name=` reads all
of it as text with no page.
