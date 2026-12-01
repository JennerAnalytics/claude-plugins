# Recipes

The helpers come from SKILL.md:

```bash
api() { curl -s -X POST "$B/api/command" -H "$H" -H 'content-type: application/json' -d "$1"; }
get() { curl -s -H "$H" "$B$1"; }
A='"agent":"my-agent"'      # the same name on every command
```

## Build a flow, run it, read results and layout, verify

```bash
get /api/clients                                             # a page must be listed
api "{\"command\":\"dialog.close\",$A}"                      # the Welcome window, if open
api "{\"command\":\"project.new\",\"arg\":\"AgentDemo\",\"params\":{\"save\":false,\"running\":true},$A}"

# 1. A program that makes a table. Its id is in state().lastAdded.ids[0].
api "{\"command\":\"program.new\",\"params\":{\"label\":\"Make data\",\"open\":false,
      \"code\":\"data work.sq; do i=1 to 5; x=i*i; output; end; run;\"},$A}"
P1=$(get /api/state | jq -r '.result.lastAdded.ids[0]')

# 2. Run it. The answer is pending "Running…". Wait for the item to end.
api "{\"command\":\"program.run\",\"arg\":\"$P1\",$A}"
until get /api/state | jq -e ".result.itemStatus[\"$P1\"] | IN(\"ok\",\"warning\",\"error\")" >/dev/null; do sleep 1; done
```

After a run, the table the program wrote **joins the flow by itself** as a data item linked
from the program: an edge `{from: P1, to: <data id>, kind: "data"}`. Use that item. Use
`data.add LIBREF.TABLE` only for a table that is in a library already. Adding WORK.SQ again
puts a second SQ item on the flow.

```bash
D=$(get /api/state | jq -r ".result.project.flows[0].edges[] | select(.from==\"$P1\" and .kind==\"data\") | .to")

# 3. A second program, connected to the data item.
api "{\"command\":\"program.new\",\"params\":{\"label\":\"Summarise\",\"open\":false,
      \"code\":\"proc means data=work.sq; var x; run;\"},$A}"
P2=$(get /api/state | jq -r '.result.lastAdded.ids[0]')
api "{\"command\":\"flow.link\",\"params\":{\"from\":\"$D\",\"to\":\"$P2\"},$A}"
#   status: "Summarise reads SQ now: its DATA= names it"

# 4. Lay it out. node.move places one item by hand; flow.arrange lays out the whole flow once
#    and writes the positions, so state() shows them.
api "{\"command\":\"node.move\",\"arg\":\"$P2\",\"params\":{\"x\":400,\"y\":0},$A}"
api "{\"command\":\"flow.arrange\",$A}"

# 5. Run the whole flow and wait on events, not on the 1 MB state.
api "{\"command\":\"flow.run\",$A}"
SEQ=0
while :; do
  R=$(get "/api/events?since=$SEQ&wait=20000"); SEQ=$(echo "$R" | jq '.result.seq')
  echo "$R" | jq -e '.result.events[] | select(.kind=="flowRun" and .active==false)' >/dev/null && break
done
get /api/state | jq '.result.flowRun'            # {active:false, done:2, ok:true, ...}

# 6. Read the results and the layout as data.
get "/api/results?item=$P2" | jq '.result | {status, errors, warnings, tables}'
#   tables[0] = {title:"The MEANS Procedure", columns:[Variable,N,Mean,...], rows:[[x,5,11.0,...]]}
get /api/state | jq '.result.project.flows[0] | {nodes: [.nodes[] | {id,type,label,position}], edges}'
get /api/describe | jq -r '.result'              # the same, as text, with "at x,y"

# 7. Save it, then verify once with a picture.
api "{\"command\":\"project.save\",\"arg\":\"AgentDemo\",$A}"       # value {name, written}
api "{\"command\":\"workspace.select\",\"arg\":\"processFlow\",$A}"
curl -s -fo flow.png -H "$H" "$B/api/screenshot?format=png"          # then read flow.png
```

Watch out for:
- **Waiting for a run.** `GET /api/results?item=` is an error until the item has run. Poll
  `itemStatus` or wait on events instead.
- **`otherAgents` in an answer** means a command without your `agent` name, or another agent,
  acted in the last 30 s. Always send the same name.
- **Auto Arrange.** With `flow.autoArrange {on:true}` the canvas draws a computed layout that
  `state()` does not hold. Read the drawn boxes from `/api/ui/snapshot` (`testId`
  `rf__node-<id>`), or use `flow.arrange`.
- **(0,0) means "not placed".** The canvas moves a node at exactly (0,0) under the others when
  it draws the flow. `flow.arrange` can put the first item there, so the screenshot may show
  Make data below SQ while `state()` says (0,0). Compare `state()` with the snapshot boxes
  before you report a layout, and don't move a node to (0,0) yourself.
- **Flow items in the snapshot have no name.** In `/api/ui/snapshot` a flow item is a `group`
  with `name: ""`. Find it by its `testId`, `rf__node-<id>`. Links do have names
  ("Link from A to B").
- **One item at a time.** `item.select` takes one id and no command adds to a selection.
  `item.moveTo` accepts `ids`; for the rest (`edit.copy`, `item.delete`, ...) act on one item
  at a time.

## Make a notebook, run it, read its outputs

Notebooks are `.ipynb` files in the project's `notebooks/` folder, opened in JupyterLab
with the Jenner kernel. There is no command to edit one cell: write the whole notebook and
send it with `notebook.open`.

```bash
api '{"command":"project.save","arg":"Hail","agent":"claude"}'   # a never-saved project must be saved first
NB=$(python3 - <<'PY'
import json
cells = [("markdown", "# NEXRAD hail, May 2024"),
         ("code", "libname hail sasenoaa noaaset=nx3hail range='20240501:20240507';\ndata work.hail; set hail.nx3hail; run;\nlibname hail clear;"),
         ("code", "proc sgplot data=work.daily; series x=day y=n; run;")]
nb = {"nbformat": 4, "nbformat_minor": 5,
      "metadata": {"kernelspec": {"name": "jenner", "display_name": "Jenner", "language": "jenner"}},
      "cells": [{"cell_type": t, "metadata": {}, "source": s,
                 **({"outputs": [], "execution_count": None} if t == "code" else {})} for t, s in cells]}
print(json.dumps(json.dumps(nb)))
PY
)
api "{\"command\":\"notebook.open\",\"params\":{\"name\":\"hail.ipynb\",\"text\":$NB},\"agent\":\"claude\"}"
# pending while JupyterLab starts: poll notebook.list until notebooks[].status is "ready"
api '{"command":"notebook.list"}'
api '{"command":"notebook.runAll","arg":"hail","agent":"claude"}'   # answers when the run starts
```

`notebook.runAll` does not wait for the cells to finish. Wait, then
`{"command":"notebook.save","arg":"hail"}` and read the outputs from the file in the
project folder (`GET /project?name=<project>` returns its files, or read
`notebooks/hail.ipynb` on disk). Each code cell's `outputs` hold the log as `stream` text and
tables and graphs as `display_data`. Check every cell's log for ERROR before you report.
To change a notebook, send it again with `notebook.open` (it is saved as a new name if
one exists), or edit the file and send `notebook.reload`.

## Run code with no page

```bash
curl -s -H "$H" -X POST "$B/runs" -d '{"id":"r1","project":"demo","code":"proc print data=sashelp.class; run;"}'
curl -s -H "$H" "$B/runs/r1?wait=20000" | jq '{state, ok: .result.ok, log: .result.log}'   # repeat until state == "done"
curl -s -H "$H" -X POST "$B/table" -d '{"project":"demo","libref":"WORK","table":"SQ","limit":100}'
```

Saved flows, from a shell: send `flow.schedule` once (it writes `<project>/batch/`), save the
project, then run `jenner studio run AgentDemo --work <dir>`. It prints one `ok` or error line
per item.

## Tasks (PROC dialogs) with no window

```bash
api "{\"command\":\"task.add\",\"arg\":\"means\",\"params\":{\"data\":\"$D\",\"roles\":{\"analysis\":[\"x\"]},\"run\":true},$A}"
# change it later: task.update <id> {roles|options|…}; run again: task.run <id> {"replace":true}
```

To work the window as a person does: `task.open <task>`, `task.setSpec {…}`, `task.run`. Then
`state().dialog` shows the window's state.

Task windows come from the PROC records the core ships (`GET /procs`). A core built without
them says "N of N procedures came with no interface record" on the status bar, and
`task.add means` is refused with "No task or procedure means". In that case use `proc.new
MEANS {data}` or a program.

## Questions

A command that would lose something answers `pending`, and `state().ask` holds
`{id, buttons, details}`.
- Headless page: answer with `message.answer yes/no/ok/cancel`, or send the command again with
  `confirm: true` (or `replace`, `discard`, `running`, as its params say).
- Attended page: the person answers. Wait for the `ask closed` event.

## Windows, panes and tabs

```bash
api '{"command":"window.hide","arg":"projectTree"}'; api '{"command":"window.show","arg":"projectTree"}'
api '{"command":"window.size","arg":"projectTree","params":{"width":320,"split":0.5}}'
api "{\"command\":\"item.open\",\"arg\":\"$P2\"}"                 # selectSecond takes an item already open in a tab
api '{"command":"workspace.select","arg":"processFlow"}'
api "{\"command\":\"workspace.selectSecond\",\"arg\":\"$P2\"}"   # flow on the left, the program on the right
api '{"command":"workspace.frontPane","arg":"second"}'; api '{"command":"workspace.tab","arg":"results"}'
get /api/state | jq '.result | {tabs, panes, windows}'   # panes: {front:"second", main:{…processFlow}, second:{…P2}}
```

`project.new` and `project.open` open a project **beside** the ones already open. Add
`"replace": true` to put it in place of the project in front.

## A control that has no command

```bash
get '/api/ui/snapshot?interactive=true' | jq -r '.result.text' | grep -i 'theme'
api '{"command":"ui.select","params":{"ref":"e2","value":"Dark"}}'
```

Refs last only until the element redraws, so read the snapshot again after a change. Prefer a
command whenever one exists: commands survive redraws, refs do not.

## Several open projects

Add `"project":"<id or name>"` to a command, and `?project=` to state, describe, status and
results. A command to a project behind the front one stays there. `state().openProjects` lists
them all.

## An application

```bash
api '{"command":"app.list"}' | jq '.result.value.apps[] | {id, commands}'
curl -s -H "$H" "$B/app/file?app=hello-check&path=skill/SKILL.md" | jq -r '.result.text'   # the app's own skill
api '{"command":"app.open","arg":"hello-check","params":{"instance":"hc1","create":true}}'
api '{"command":"app.hello-check.greet","params":{"name":"Ada"}}'       # value {greeting:"Hello, Ada!"}
get '/api/app/state?app=hello-check'; get '/api/app/snapshot?app=hello-check' | jq -r '.result.text'
curl -s -fo app.png -H "$H" "$B/api/screenshot?app=hello-check&format=png"
```

## Steps that belong to the computer, not the Studio

These open a window of the operating system or the browser, which the API cannot answer. Use
the route on the right instead. They are not Studio gaps.

| Step | Instead |
|---|---|
| Choosing a folder (`project.browse`) | `project.open <name>` for a project the core keeps, or `POST /project` to write one |
| Picking a local file (`program.open`, `textFile.open` with no content) | pass the text: `program.open {name, code}`, `textFile.open {name, text}` |
| Saving to this computer (`textFile.saveAs`, `flow.saveAsNotebook`) | read the content through the API (`GET /project`, `GET /output-file`, `flow.exportNotebook`) and write the file yourself |
| The browser's print and page-setup dialogs (`flow.print`, `flow.pageSetup`) | `flow.printPreview`, then a screenshot |
| The browser window's size | set the viewport of the headless page you opened |
