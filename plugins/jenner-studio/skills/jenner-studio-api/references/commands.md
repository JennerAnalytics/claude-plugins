# Command catalogue

A summary of the live `GET /api/commands` (about 430 commands). The live list is the authority: fetch it, and read `what`, `arg` and `params` there before sending a command you have not used. It also lists each open app's declared commands. Descriptions below that end in `…` are cut short; the live list has them in full.

Send each as `POST /api/command {"command":…, "arg":…, "params":{…}, "agent":"<name>", "project"?:…}`. Positions (`x`, `y`) are flow-file units, the same numbers `state().project.flows[].nodes[].position` holds.

## Process flow: canvas, layout, links

| Command | arg | params | What it does |
|---|---|---|---|
| `flow.select` | flow id |  | show a process flow in the workspace |
| `flow.new` | label? |  | a new empty process flow in the project |
| `flow.rename` | flow id (default: the current flow) | { label? } | rename a process flow (Rename on its pop-up); without label: the Rename window. A name another flow has is refused |
| `flow.delete` | flow id (default: the current flow) | { confirm?: boolean } | delete a process flow and everything in it (Delete on its pop-up): without confirm the Delete Items window asks (state().confirm); confirm: true deletes. The l… |
| `flow.copy` | flow id (default: the current flow) |  | Copy on a flow’s pop-up: edit.paste then adds a copy of the whole flow as a new flow |
| `flow.properties` | flow id (default: the current flow) | { label?, description? } | the flow’s Properties window: name, what it holds, its place in the run order, a description. With params: sets them |
| `flow.move` | flow id | { to: number } (0 is first) | drag a flow’s name in the Project Tree: flows run in tree order, so this changes the order Run Project runs them in |
| `flow.grid` | flow id (default: the current flow) | { on?: boolean } (default: toggle) | Grid on the flow’s pop-up: the dotted grid, which items snap to |
| `flow.arrange` | flow id (default: the current flow) |  | Layout on the flow’s pop-up: every item where the layered layout puts it, left to right in run order, once |
| `flow.autoArrange` | flow id (default: the current flow) | { on?: boolean } (default: toggle) | Auto Arrange on the flow’s pop-up: the Studio lays the flow out whatever is added or moved; off, items stay where they are put |
| `flow.layoutMode` | file / auto |  | positions from the file or auto-layout |
| `flow.zoom` | in / out / fit / percentage |  | the status bar’s zoom control for the process flow; anything else is refused |
| `flow.background` | default / white / blue / green / yellow / grey | { flow?: flow id } (default: the current flow) | Background Color ▸ on the flow’s pop-up: the canvas colour, from the theme’s tokens; saved with the flow |
| `flow.link` |  | { from, to, bind?: boolean } | a manual link: a dashed link that makes from run before to; a note at either end attaches the note to the item instead (note.attach); refused when to already r… |
| `flow.linkStart` | item id (default: selected) | { cancel?: boolean } | Link to… on an item’s pop-up (click-to-connect): the next item.select -- a click on another item -- links this one to it with flow.link (a note attaches to it). Escape (… |
| `flow.unlink` |  | { from, to } | remove a link between two items; a note at either end is detached from its item (note.attach null) |
| `flow.menu` | flow id (default: the current flow) | { x, y, where?: 'tree' / 'canvas' / 'app', at?: { x, y } } | a process flow's pop-up: where 'tree' (its name in the Project Tree): Run, Schedule, Copy, Paste, Delete, Rename, Properties; where 'app' (the row of the appli… |
| `flow.run` | flow id (optional) |  | run a process flow in dependency order on the engine; watch state().flowRun ({ active, done, ok }) and state().itemStatus; results in state().project.runs[id] (html, log… |
| `flow.runBranch` | node id |  | run an item and everything downstream of it |
| `flow.schedule` | project / flow |  | Schedule: the command line to run the project from the machine’s scheduler (cron, or Task Scheduler on Windows), copied |
| `flow.exportAllCode` | flow id (default: the flow in front) | { export?: true, items?: [node id], include?: boolean, wrapper?: boolean } | Export All Code… on a process flow’s pop-up menu: as project.exportAllCode, for one flow |
| `flow.exportNotebook` | flow id or name (default: the flow showing) |  | File › Export › Export as Notebook… and the flow's pop-ups: the flow's items in run order as the cells of a notebook for the Jenner kernel, copied into the projec… |
| `flow.printPreview` |  |  | Print Preview: the Print preview window, the process flow as it prints, page by page; state().printPreview ({ zoom, page, twoPages, pages }) |

## Flow items (nodes)

| Command | arg | params | What it does |
|---|---|---|---|
| `item.select` | node id |  | make an item active (the data a task opens on) |
| `item.deselect` |  |  | clear the item and link selection on the flow (a click on the empty flow); Delete then acts on nothing |
| `item.open` | node id |  | open an item (double-click, or Open on its pop-up): a task or query its window, a program its editor (empty when the project holds no code for it), data its grid, a resu… |
| `item.place` | node id | { x, y } | a Project Tree item dropped on the flow: moves it there if in this flow; a table or program from another flow is added here |
| `item.run` | node id | { open?: data node id } (Yes on the runProducer question: opens that data item once the run ends) | run one program or task |
| `item.rename` | item id (default: the table, program or result in front whe… | { label } (without: opens the Rename window) | rename an item |
| `item.delete` | item id (default: where the user last clicked: in a Data Gr… | { confirm?: boolean, cut?: boolean } | delete an item, the tables and results it writes and the notes on them, not the tasks that read them: without confirm the Delete Items window asks and lists them (state(… |
| `item.moveTo` | flow id or name | { ids?: item ids } (default: the selected items) | Move To ▸ flow on the pop-up of Ctrl-click selected items: the items, their notes and the links among them go to the other flow, clear of what is there; state().lastAdde… |
| `item.properties` | item id (default: the current workspace item) |  | the Properties window of a data item (Properties for table), a program, a task (Properties for List Data; state().taskProperties) or a result (Proper… |
| `item.condition` | item id (default: selected) | { condition: { name, kind: macro / date / rows, subject: the macro variable or table, op: = / ^= / < / <= / >… | the item runs only when a macro variable, today’s date or a table’s row count compares as asked |
| `item.export` | item id (default: the current workspace item) |  | export an item as a file (data → CSV, result → HTML, program → .sas, note → .md, log → .log, flow → JSON); Export ▸ on an item’s pop-up; the API reads it from state().la… |
| `item.menu` | item id (default: selected) | { x, y }? | the item’s pop-up menu: Open, Run, Modify, Run Branch from…, Move To ▸ (with Ctrl-click selected items), Link item to ▸, Add Note, Rename, Copy, Cut, Paste, Delete, Expo… |
| `node.move` | node id | { x, y } | move an item on the canvas (a drag, the arrow keys); refused in the auto layout, where the Studio places the items |
| `node.remove` | node id | { confirm?: boolean } | remove an item from the flow, as item.delete: without confirm the Delete Items window asks; confirm: true deletes |
| `link.select` |  | { from, to } | select a link line (a click on it); Delete then asks to delete it |
| `link.delete` |  | { from, to, confirm?: boolean } (default: the selected link) | delete a manual (dashed) link: without confirm the Delete Items window asks (state().confirm); confirm: true deletes. A data line cannot be deleted (refused) |
| `link.rename` |  | { from, to, label? } | name a manual link (Rename on its pop-up); drawn on the line. Without label: the Rename window. An empty label removes the name |
| `link.properties` |  | { from, to, label? } | the link’s Properties window: from, to, kind and name; with label: sets the name (link.rename) |
| `link.menu` |  | { from, to, x, y } | a link line’s pop-up: Delete, Rename, Properties; greyed for a data line (what a task reads). state().popupMenu lists it |
| `note.new` |  | { attachTo?: item id, detached?: boolean, x?, y?, text?, open?: boolean } | File › New › Note, Add Note, New ▸ Note on the flow: a note attached to the item named, else the selected item, else the active table, opens in a Note window and shows o… |
| `note.set` | note id (or params.id; default: the open note) | { id?, text } | replace a note’s Markdown (notes/<name>.md, written on the next save; a note whose file is missing is blank until then). Read it back with note.get or state().project.no… |
| `note.get` | note id (or params.id; default: the open note) |  | read a note: state().lastNote is { id, label, ref (its .md file), text (Markdown), mode } |
| `note.edit` | note id (or params.id; default: the open or selected note) | { split?: boolean } | edit a note’s Markdown: Edit in the Note window, or a double-click on the rendered note or its sticky box; split: true shows the editor and the rendered note side by sid… |
| `note.view` | note id (or params.id; default: the open or selected note) |  | show a note rendered (Done, or Ctrl+Enter in the editor): GitHub-flavoured Markdown with headings, lists, task lists, tables, quotes, code and links; raw HTML is shown a… |
| `note.expand` | note id (default: selected) | { on?: boolean } (default: toggle) | a note on the flow as a sticky text box (Expand on its pop-up) or folded to its icon (× on the box) |
| `note.resize` | note id | { width, height } (flow-file units) | the size of a note’s sticky box (dragging its edges) |
| `note.attach` | note id | { to: item id / null } | the item a note is attached to (its Properties): linked to it on the flow and nested under it in the Project Tree; null for the whole flow |

## Workspace, tabs, panes, docked windows, Project Tree

| Command | arg | params | What it does |
|---|---|---|---|
| `workspace.select` | item id / processFlow |  | switch the workspace item |
| `workspace.tab` | program / log / outputData / results / input / code |  | switch the current item’s tab (Results, Code, Log…); another name is refused |
| `workspace.close` | item id (default: current) |  | close an open workspace item; the process flow stays |
| `workspace.layout` | single / stacked / sideBySide |  | lay the workspace out |
| `workspace.maximizeToggle` |  |  | maximize the workspace (Ctrl+M) |
| `workspace.selectSecond` | item id (empty clears) |  | show an open item in the second pane of a split workspace; splits side by side if single. Name another project and its tab goes there, and that project comes forward whi… |
| `workspace.second` |  | { command, arg?, params? } | a command from the second pane’s own toolbar row or tab menu: that pane comes forward, and it acts on the item that pane shows, in its project (Run, Export, Properties…) |
| `workspace.main` |  | { command, arg?, params? } | a command from the top toolbar row or its tab menu, which are the main pane’s: that pane comes forward, and it acts on the item that pane shows, in its project |
| `workspace.frontPane` | main / second |  | bring a pane of a split workspace forward, as a press or a key in it does: global menus and commands then act on its tab, in its project (state().panes) |
| `workspace.closeSecond` |  |  | × on the second pane: the workspace is one pane again |
| `tab.list` |  |  | the workspace’s tabs (▾ at the end of the tab strip): state().tabs lists each open item in order, { id, kind, label (the whole name the tab shows, cut short on screen),… |
| `tab.activate` | item id, 1-based position, or the tab’s label |  | choose a workspace tab (click, or pick it from the ▾ list); it scrolls into view |
| `tab.close` | item id, 1-based position, or label (default: current) |  | × on a workspace tab; the Process Flow tab stays |
| `tab.next` |  |  | the next workspace tab, round to the first (Ctrl+Tab, Ctrl+PageDown) |
| `tab.prev` |  |  | the previous workspace tab, round to the last (Ctrl+Shift+Tab, Ctrl+PageUp) |
| `window.show` | processFlow / a window id (projectTree, servers, applicatio… | { open?: true } | View’s window items: a window shows, or goes when it is showing; with open: true one showing stays as it is |
| `window.hide` | projectTree / resources / a window id |  | × on a docked window’s title bar, or Hide on its arrow: the window closes; View shows it again |
| `window.dock` | projectTree / resources | { side: left / right } | Dock Left / Dock Right from a docked window’s arrow; the two windows share a side |
| `window.size` | projectTree / resources | { width?: px (160–800), split?: 0.15–0.85 } | resize the docked windows: width is their column, split the Project Tree’s share of it (the Resources pane takes the rest); a drag of the splitter on the column’s edge o… |
| `window.autoHide` | projectTree / resources | { on?: boolean } | Auto Hide: the window folds to a tab at its edge and shows on hover |
| `tree.select` | flow:<id>, item:<id> or notebook:<path>; none for the proje… |  | a row of the Project Tree chosen: its project (name it with `project`) comes forward, with the row’s tab |
| `tree.toggle` | flow id / item id / programs:<flow id> / notebook id | { open?: boolean } (default: toggle) | the Project Tree’s expand / collapse box beside a flow, an item with items under it, or a flow’s Programs group; state().treeCollapsed lists the folded ones. A notebook’… |
| `theme.set` | legacy / light / dark / system |  | switch the theme (system by default); system follows the operating system’s light or dark as it changes; state().theme is the choice, state().themeApplied the sheet drawn |
| `language.set` | a language tag the Language picker offers: en, cs, da, de,… |  | switch the interface language without a reload, as the picker does; another tag is refused |

## Projects

| Command | arg | params | What it does |
|---|---|---|---|
| `project.new` | name? | { save?: boolean, running?: boolean } (without running, a run or import still going on asks first: state().as… | a new empty project with one process flow. The last project’s tabs and second pane close, and its search, Link to…, question, Data History items and Project Log sections… |
| `project.open` | name? (a core project folder), or the absolute path of a fo… | { name?, files?, save?: boolean, running?: boolean } (without running, a run or import still going on asks fi… | File › Open › Project: a core project by name, a folder, or files passed by the API; the last project’s tabs and the rest close, as with project.new |
| `project.save` | project name on the core, or the absolute path of a folder… |  | File › Save: write the project’s files to the core under its name; with no name yet, the Save window (project.pick save); state().lastExport holds what was written |
| `project.saveAs` | the new project name, or a chosen folder’s absolute path |  | File › Save As: write the project under another name, or into a folder chosen with project.browse save, which it keeps |
| `project.saveAll` |  |  | File › Save All: the project with its programs and notes |
| `project.close` |  | { save?: boolean, temporary?: boolean, running?: boolean } (without running, a run or import still going on a… | File › Close Project: an empty project in its place, the changes saved first on Yes; the last project’s tabs and the rest close, as with project.new |
| `project.list` |  | { why?: a status } (said instead of the count once the list is in) | list the project folders the core keeps (state().projects) |
| `project.run` |  |  | run every flow of the project in Project Tree order |
| `project.properties` |  | { name?, description? } (without: opens the window, state().projectProperties) | File › Project Properties: the project’s name, description, where it is kept and what it holds |
| `project.search` | text |  | filter the Project Tree by label (empty clears) |
| `project.exportAllCode` |  | { export?: true, items?: [node id], include?: boolean, wrapper?: boolean } | File › Export › Export All Code: the window; with export: true, writes one .sas file of every item’s code in run order (the project’s LIBNAMEs and prompt values first) w… |
| `project.browse` | open / save | { after?: a command, run once the project is saved } | the Open Project / Save Project As window’s Browse…: the desktop app’s folder chooser (none elsewhere: refused). open opens the project in the folder chosen, where it is… |
| `project.forget` | a name or folder path in File › Recent Projects |  | take a project off File › Recent Projects (what Yes does when a folder there is gone) |
| `project.recover` | restore / discard | { save?: boolean, running?: boolean } (restore, and discard once the copy is open: without running, a run or… | answer the recovery copy a past session left in this browser (state().ask recoverProject, Restore / Discard / Cancel): restore opens it as a changed project, discard del… |

## Programs and editor

| Command | arg | params | What it does |
|---|---|---|---|
| `program.new` | label? | { code?, label?, x?, y?, open?: boolean } (open defaults to true) | add a program to the current flow (File › New › Program) and open its editor |
| `program.setText` | node id | { code } | replace a program’s text |
| `program.run` | node id (optional) |  | run a program on the engine (with its Code Submission code around it); results and log come back on its tabs |
| `program.runSelection` | node id (optional) | { text? } or { from, to } (character offsets in the program); default: the editor’s selection | Run Selection: run only the highlighted part of the program; refused when nothing is selected |
| `program.open` | name | { name?, code } (none: a file picker) | File › Open › Program: add a program from text; without code, pick a file and add it |
| `program.template` | IML / OPTMODEL / PYTHON / R / FCMP / SQL | { data?: data item id, label?, x?, y?, open?: boolean } | File › New › Program Template: a program in that language that reads its first input table (&_input1) and writes a WORK table; with data the table is linked in as that i… |
| `program.inputs` | program node id (optional: the open or selected program) | { inputs: [{ data, name? }] } (every input once, in the new order; a name left out stays as it is) / { data,… | a program’s input tables: every data item linked into a program (flow.link) is one, in link order, and each run first sets &_input_count, &_input1 … &_inputN (LIBREF.MEM… |
| `program.properties` | node id (optional) | { label?, file?, options?: { style?, codeBefore?, codeAfter? }, inputs?: [{ data, name? }] } to set; { page?… | Properties for a program: General (label, file path of an unembedded program), Input Data (its input tables, their order and macro variables, as program.inputs), Results… |
| `program.saveAs` | program id (default: open) |  | Save Program As: hand the .sas file over and mark the program unembedded |
| `program.format` | program id (default: open) |  | Format Code on the program pop-up |
| `proc.new` | PROC name | { data?: item id (a data item, or a task / result / program: its table), x?, y?, open?: boolean } | new program with a `proc NAME data=<table>; run;` skeleton (procedures without a task window; drag one onto a table); with data it is fed by that item (on a task: the ta… |

## Running

| Command | arg | params | What it does |
|---|---|---|---|
| `run.stop` |  |  | stop the items running now, and end a flow run there; a core that cannot cancel a run (its /health has no cancel) lets the running item finish and ends a flow run before… |
| `item.run` | node id | { open?: data node id } (Yes on the runProducer question: opens that data item once the run ends) | run one program or task |
| `flow.run` | flow id (optional) |  | run a process flow in dependency order on the engine; watch state().flowRun ({ active, done, ok }) and state().itemStatus; results in state().project.runs[id] (html, log… |
| `project.run` |  |  | run every flow of the project in Project Tree order |

## Tasks (PROC dialogs) and queries

| Command | arg | params | What it does |
|---|---|---|---|
| `task.add` | task id (a task id, or a PROC id such as means), or… | { data?: item id / libref.table, roles?, options?, outputs?, title?, x?, y?, open?: boolean, run?: boolean } | add a task item reading a data item, linked to it (drag a task or a task template onto an item). data may name a task, query, program or result: the task then reads the… |
| `task.open` | task id, <task id>:wizard (its wizard: summaryStatistics, s… | { protect?, data?: item id / libref.table, ...Partial<QuerySpec> } (data and the spec: queryBuilder / filterA… | open a task dialog on the selected program, task, query or result’s table (the one it writes, else the one it reads, else none, as a drop on it), else on the data item l… |
| `task.setSpec` |  | TaskSpec (fields merge; roles, codeWords, options, sections, view and variables one key at a time, so one opt… | change the open task dialog’s choices, as its pages do. A number option outside its bounds is kept as typed, and Run and Save refuse it with the reason: List Data’s rows… |
| `task.update` | task node id (default: selected) | Partial<TaskSpec>: { roles?, options?, title?, footnote?, outputs? } | change a saved task’s choices without its window (Modify, then OK): they merge in as task.setSpec’s do, and the code is written again |
| `task.run` | task id | TaskSpec & { replace? } (optional) | run the open dialog, a task item (arg: its node id) again, or a task headlessly on the active data; params merge into its choices as task.setSpec does. A task run before… |
| `task.modify` | task or query node id (default: the result or output table… |  | reopen a task or query with its saved choices (Modify Task on a result or on the Data Grid of a table it wrote) |
| `task.code` |  | { code } | the task’s code, edited (the Code Preview for Task window’s box, on leaving it or Ctrl+Enter): the open window’s roles, options, outputs, titles and footnotes follow the… |
| `task.save` |  | spec patch? (fields merge as task.setSpec’s do) | Save on a task window: keep the task in the project without running it |
| `task.setData` | task or query node id (default: the open task window) | { data: item id / LIBREF.MEMBER / file:<name> / null, replace?: boolean } | the table a task reads: a library table not on the flow joins it left of the task; a SAS data file joins the flow, a text file or workbook is imported first (its wizard)… |
| `tasks.browse` | myTasks / browse (default: myTasks) |  | Tasks › Browse: the Tasks window of its own, MY TASKS (Recent and Favorite Tasks) or BROWSE (filters, search, every task); state().tasksBrowser |
| `query.open` | queryBuilder / filterAndSort | { protect?, data?: item id / libref.table, ...Partial<QuerySpec> } | open the Query Builder (or Filter and Sort, every column kept) on `data` or the active data table (Query Builder… and Filter and Sort… on a data item’s pop-up,… |
| `query.set` | query node id (optional: change a saved query without its w… | Partial<QuerySpec>: columns (names or { source: t1.x or an expression, name?, label?, format?, length?, summa… | merge choices into the open query, or into a saved one |
| `query.steps` | query node id (optional: a saved query; else the open one) | { refresh?: boolean (count again, cached or not) } | count the rows after every step of the query (its steps) in ONE engine run, in the project's session (its librefs, macro variable… |
| `query.preview` | query node id (optional, as query.steps) | { step?: number (default the last), limit?: number (default 100), offset?: number (default 0) } | the rows after one step of the query: PROC SQL OUTOBS= writes the first offset + limit to WORK._STUDIO_QSTEP and the core's table routes read limit rows from offset (POS… |
| `query.run` | query node id (optional: run a saved query again, no window) | Partial<QuerySpec>? (as query.set) | run the open query (or a saved one, or with no dialog a query on the active data with the given spec): PROC SQL into the output table. Re-running a Query Builder query t… |
| `query.cancel` |  | { discard?: boolean } | Cancel on the open Query Builder or Filter and Sort (Escape and dialog.cancel reach it too): closes the window, the saved query as it was. A query changed since the wind… |

## Data

| Command | arg | params | What it does |
|---|---|---|---|
| `data.add` | libref.table | { x?, y?, flow? } (flow-file units; the drop point) | add a library table to the flow as a data item, where it was dropped; state().lastAdded.ids[0] is its id; its columns arrive from the engine in state().tables[ref] |
| `data.openTable` | libref.table |  | add a library table to the flow and open it |
| `data.open` | LIBREF.MEMBER / file:<name in Servers › Files> (none: the O… |  | File › Open › Data: add a table to the project and show it; a raw data file (.csv, .tsv, .txt, .dat, .tab) opens as text in a tab of its own, as textFile.open does, with… |
| `data.new` | name? | NewDataSpec? ({ name, library, columns, replace? }); with params the table is made at once, but a name that e… | File › New › Data: the New Data wizard |
| `data.import` |  | { name, base64 }: the bytes of a workbook, of a data file, or of a text file (read in spec.encoding: by defau… | File › Import Data: the Import Data wizard on a file from this computer; finish: true imports at once. A .sas7bdat, .parquet or .avro file is no text: where the server t… |
| `data.export` | data item id (default: the open grid’s or the active table) | { spec?: Partial<ExportSpec>, finish?: boolean } | Export data-table-name: the Save window (Save as type, Local Computer or Servers); export.finish writes the file, and one for this computer downloads; state().lastExport… |
| `data.where` | expression (empty clears; absent opens the Where window) |  | filter the open grid’s rows: col op value, contains, in (…), is missing, and / or; the Where belongs to its table (state().where): a table put in its place or deleted dr… |
| `data.setCell` |  | { row, column, value } | edit a cell of the open table (update mode); text is read as the grid reads what is typed, and a value the column cannot hold is refused with the reason; a table read fr… |
| `data.close` | data item id (default: the open or active table) |  | Close Data on a data item’s pop-up: the grid closes and the rows read from the engine are let go; the item stays in the flow |
| `servers.explore` | LIBREF.MEMBER |  | Explore on a table’s pop-up in Servers: its rows in a window, not added to the project; listed in Data Exploration History; state().explore |
| `servers.refresh` | lib:<libref>? (Refresh on a library or table pop-up: the sa… |  | Refresh on the Servers toolbar: reload libraries, tables and files, check the engine |
| `servers.disconnect` |  |  | Disconnect on the Servers toolbar: forget the engine until Refresh |
| `file.add` | file name in Servers › Files (state().serverFiles), or in S… | { x?, y?, open?: boolean, finish?: boolean, spec?: Partial<ImportSpec>, root?: 'workspace' } (flow-file units… | a server file dragged onto the flow: a .sas file becomes a program holding its code; a .sas7bdat, .parquet or .avro file joins it as a table, its folder a library (ECLIB… |
| `fileDialog.lookIn` | a place id from state().fileDialog.lookIn: top, project, li… |  | the open file dialog (Open Data, Save File, the project picker) shows that place, as Look in does; the place it opened in and its sort are kept for the person (localStor… |
| `fileDialog.select` | a row’s name in state().fileDialog.entries (case does not m… |  | select a row, as a click does: an item’s name goes into File name |
| `fileDialog.ok` |  |  | press Open or Save: go into the folder selected, or answer the row or name in File name; refused while the button is grey (state().fileDialog.canOk) |
| `textFile.open` | a raw data file’s name in Servers › Files (state().serverFi… | { name, text } a file of this computer, its text given (none of arg, name or text: this computer’s file picke… | File › Open › Data on a raw data file: its text in a tab of its own (id textFile:server:<name> or textFile:local:<name>), which no task can use as its data; only Import… |
| `textFile.set` | text file tab id (default: the tab in front) | { text } (the whole text) | replace a text file’s text, as typing in its tab does; nothing is written until textFile.save |
| `textFile.save` | text file tab id (default: the tab in front) |  | Save on a text file’s tab (Ctrl+S in its text): a server file is written back in Servers › Files; refused for one in a folder or with a name the server would change (a s… |

## Results, logs, graphs

| Command | arg | params | What it does |
|---|---|---|---|
| `result.refresh` |  |  | run the current result’s task again |
| `result.export` | file / step | { id?: result item id (default: the current result), spec?: Partial<{ type: 'html' / 'pdf' / 'rtf' / 'text' /… | Export ▾ on the results toolbar: file, the Save window (Export <result>…); step, the Export wizard (… As A Step In Project…), whose Finish adds an Export File item after… |
| `result.properties` | result item id (default: the current result) | { label?, style? } (without: opens the window; with: its OK) | Properties for a result: a new label, or a new style, drawn again at once without changing the task |
| `log.next` |  |  | Log toolbar ↓: the next note, warning or error; on the Project Log, the next section, opened. Refused when no log is shown |
| `log.prev` |  |  | Log toolbar ↑: the previous note, warning or error; on the Project Log, the previous section |
| `graph.show` |  | { item?: result or program id (default: current), graph?: its graph file, e.g. sgmap.svg (default: the first)… | Enlarge on a graph of a run’s results: the graph over the Studio, fitted, its data tips on hover; Esc closes |
| `graph.close` |  |  | Close the enlarged graph |
| `projectLog.open` |  |  | open the Project Log: every item’s last log |

## Windows, questions and the screen

| Command | arg | params | What it does |
|---|---|---|---|
| `dialog.close` |  |  | close the open dialog; the file dialog (Open Data, Save File, the project picker) closes alone, as its Cancel does |
| `dialog.cancel` |  |  | Escape: the window on top (the one opened last; a pop-up menu or message is on top of its window) does what its Cancel does (Close where it has none) and the windows und… |
| `dialog.showLists` | on / off |  | draw every drop-down list of the open window open, its choices listed (for a screenshot of what each list offers); off draws them closed again |
| `dialog.tall` | on / off |  | let the open task window grow to its content (for a screenshot of a long page: GET /api/screenshot?selector=[data-testid="task-dialog"] then shows every row); off gives… |
| `message.answer` | yes / no / cancel / ok |  | answer the question the Studio is asking (state().ask): delete rows, protect the data before a task, replace a task’s results, close a project with temporary data (ok) |
| `options.set` |  | Partial<StudioOptions>: e.g. resultFormats: ('html' / 'pdf' / 'rtf' / 'text' / 'excel' / 'powerpoint')[] (Res… | change options (kept in the browser) |
| `options.page` | page |  | switch the Options window’s page |
| `ui.click` |  | { ref, double?: boolean } | click a control of the Studio itself by its ref (GET /api/ui/snapshot), with the events a mouse sends, scrolled into view first. Refused when the control is gone, disabl… |
| `ui.type` |  | { ref, text, replace?: boolean (default true), submit?: boolean, commit?: boolean (default true) } | type into a field of the Studio itself by its ref, key by key, then commit it as a person leaving it does; submit: true presses Enter instead; commit: false leaves it un… |
| `ui.select` |  | { ref, value: option value or label (or a list) } | pick an option of a select, listbox, radio group or tab list of the Studio itself by its ref. Refused as ui.click is, and for an option it does not have, naming those it… |
| `edit.undo` |  |  | undo the last change to the project or to a table’s data in the grid |
| `edit.redo` |  |  | redo the change just undone |
| `edit.copy` | item id (default: selected) |  | copy a program, note, task or query for Paste; a result is refused (copy what makes it). With no item named, a person’s press of the main toolbar or the Edit menu, made… |
| `edit.cut` | item id (default: selected) |  | copy, then delete the item. With no item named, a person’s press of the main toolbar or the Edit menu, made while the focus is in the program editor (and the focus move… |
| `edit.paste` |  | { flow?: flow id, x?, y? } (flow-file units: the point clicked on the canvas) | paste what Copy or Cut holds: an item into the flow named (default: the current one) under a new name, at the point if given; a data item pastes as a shortcut to the sam… |

## Applications

| Command | arg | params | What it does |
|---|---|---|---|
| `app.list` |  |  | the applications the core has: installed in its apps folder, and under development (dev: true: in its development folder or registered where they sit), which open whatev… |
| `app.open` | app id | { instance?: name, create?: true } | open an application. With no instance: its start screen, which lists its instances and New (value: { start: true, instances }). With instance: that instance in a tab of… |
| `app.newInstance` | app id | { name, sample?: true } | make a new instance of an application, `applications/<name>/`, and open it in a tab of its own; a name that is taken is refused. Name it on later calls with "project": "… |
| `app.instances` | app id (default: the app whose tab is current) |  | list the application’s instances on the core: name, folder, last opened, and whether each has a tab (value: { id, instances }) |
| `app.close` | app id (default: the app whose tab is current) |  | close an application instance’s tab (say which with "project" when several are open), or its start screen; its folder stays. With a run going it asks first (message.answ… |
| `app.reload` | app id (default: the app whose tab is current) |  | load an application’s page again; answers once it is ready |
| `app.command` | app id (default: the app whose tab is current) | { name, params? } | call a command an application declares, as app.<id>.<name> does; value: what its handler returned |
| `app.click` | app id (default: the app whose tab is current) | { ref, double?: boolean } | click a control of an application by its ref (GET /api/app/snapshot), with the events a mouse sends; value { ref, did, value? } |
| `app.type` | app id (default: the app whose tab is current) | { ref, text, replace?: boolean (default true), submit?: boolean, commit?: boolean (default true) } | type into a field of an application, key by key, with input events, then commit it as a person leaving the field does, so its change event fires (with DevTools input the… |
| `app.select` | app id (default: the app whose tab is current) | { ref, value: option value or label (or a list) } | pick an option of a select (or a listbox, radio group, tab list) of an application |
| `app.key` | app id (default: the app whose tab is current) | { ref?, key: Enter / Tab / Shift+Tab / Escape / a / Control+a … } | press a key on a control of an application (default: the one focused); Enter or Space on a button clicks it, Tab moves the focus |
| `app.scroll` | app id (default: the app whose tab is current) | { ref?, dx?, dy?, to?: top / bottom } | scroll an application’s page, or one of its elements |
| `app.drag` | app id (default: the app whose tab is current) | { ref, to?: ref, dx?, dy? } | drag a control of an application onto another, or by an offset (pointer events, and drag-and-drop events for a draggable one) |
| `app.wait` | app id (default: the app whose tab is current) | { idle?: true, ref?, text?, work?: id, timeout?: ms (≤ 25000, default 10000) } | wait until an application is idle (no SDK call under way and its page still for 200 ms), shows the element of a ref, or says a text |
| `app.runs` | app id (default: the app whose tab is current) |  | an instance’s runs, as data: value { app, instance, running: [itemId], runs: [{ itemId, label, program, at, status, ms?, errors?, warnings?, cancelled? }] } (the last 10… |
| `app.stop` | app id (default: the app whose tab is current) | { timeout?: ms (≤ 25000, default 15000) } | stop an application’s runs under way, as Stop does for the items running now, but only that app’s (JennerApp.stop() from the app itself); answers once they have ended, v… |
| `app.prereqs` | app id (default: the app whose tab is current) | { refresh?: boolean } | what the engine has of what an application’s jenner-app.json requires (requires: { jenner, procs, python, meridian, optional }), checked when the app opens: value { stat… |
| `app.validate` | app id (default: the app whose tab is current) |  | check an application’s folder: its manifest, entry page, strings, skill and the SDK script; value { ok, problems: [{ path, message, severity }] } |
| `app.audit` | app id (default: the app whose tab is current) |  | list every control of an open application with no accessible name, or tied to no command its manifest declares (data-command, data-param); value { controls, issues: [{ r… |
| `app.new` | the new app’s id (a-z, 0-9, -; also params.id) | { template?: "blank", title?, open?: boolean, dev?: boolean } | make an application folder from a template (jenner-app.json, index.html, main.js with the SDK wired in, style.css, programs/, skill/SKILL.md, strings/en.json), in the de… |
| `app.dev` | app id |  | open an application for development: as app.open, and its folder is watched, so a file written (POST /app/file) reloads it |
| `app.properties` | app id (default: the app whose tab is current) |  | Application Properties, as an instance’s row’s pop-up in the Project Tree opens it: what its manifest says and where it is on this core, read only; value { app, t… |
| `app.install` | the full path of a .jennerapp on the core’s computer |  | install an application from its package once it verifies: signed by a key the core trusts, every file the one it lists. An earlier version waits in <apps>/.previous; val… |
| `app.uninstall` | app id (default: the app whose tab is current) |  | uninstall an application: its tab closes and its folder moves to <apps>/.previous; its data stays. An app under development is not installed, so it is refused: its folde… |

## Everything else, by prefix

Names only; read their entries in `GET /api/commands`.

- **app**: `app.exit`, `app.feedCheck`, `app.feedRedeem`, `app.inputs.bind`, `app.inputs.candidates`, `app.inputs.check`, `app.inputs.code`, `app.inputs.contract`, `app.inputs.decide`, `app.inputs.export`, `app.inputs.import`, `app.inputs.profile`, `app.inputs.source`, `app.inputs.status`, `app.inputs.suggest`, `app.inputs.unbind`, `app.libraries.checkFile`, `app.libraries.columns`, `app.libraries.forget`, `app.libraries.list`, `app.libraries.open`, `app.libraries.places`, `app.libraries.tables`, `app.libraries.testFolder`, `app.libraries.use`, `app.libraries.useFile`, `app.libraries.useFolder`, `app.libraries.useSample`, `app.menu`, `app.options`, `app.package`, `app.welcome`
- **column**: `column.page`, `column.properties`
- **data**: `data.appendRow`, `data.changeFile`, `data.columnWidth`, `data.copyColumn`, `data.copyRows`, `data.cutColumn`, `data.cutRows`, `data.deleteColumn`, `data.deleteRows`, `data.exportStep`, `data.formats`, `data.insertColumn`, `data.insertRows`, `data.labels`, `data.loadMore`, `data.pasteColumn`, `data.pasteRows`, `data.protectToggle`, `data.rowHeight`
- **dataHistory**: `dataHistory.clear`
- **export**: `export.finish`, `export.page`, `export.set`
- **expr**: `expr.ok`, `expr.open`, `expr.set`
- **favorites**: `favorites.add`, `favorites.remove`
- **feedback**: `feedback.close`, `feedback.fold`, `feedback.open`, `feedback.send`
- **fileDialog**: `fileDialog.name`, `fileDialog.open`, `fileDialog.sort`, `fileDialog.type`, `fileDialog.up`
- **flow**: `flow.pageSetup`, `flow.print`, `flow.saveAsNotebook`
- **format**: `format.pick`, `format.set`
- **git**: `git.author`, `git.branchCreate`, `git.clone`, `git.commit`, `git.deviceCancel`, `git.devicePoll`, `git.deviceStart`, `git.diff`, `git.fetch`, `git.init`, `git.job`, `git.log`, `git.merge`, `git.mergeAbort`, `git.pull`, `git.push`, `git.refresh`, `git.remote`, `git.reset`, `git.resolve`, `git.restore`, `git.signIn`, `git.stage`, `git.switchBranch`, `git.unstage`
- **graph**: `graph.openTab`, `graph.pin`, `graph.save`, `graph.zoom`
- **help**: `help.about`, `help.license`, `help.open`
- **import**: `import.field`, `import.finish`, `import.page`, `import.set`
- **insertColumn**: `insertColumn.more`
- **libraries**: `libraries.browse`, `libraries.check`, `libraries.expand`, `libraries.forget`, `libraries.select`, `libraries.set`, `libraries.tab`, `libraries.test`, `libraries.use`
- **library**: `library.assign`, `library.page`, `library.set`, `library.test`
- **log**: `log.summaryToggle`
- **newData**: `newData.finish`, `newData.page`, `newData.paste`, `newData.set`
- **note**: `note.setText`
- **notebook**: `notebook.close`, `notebook.delete`, `notebook.export`, `notebook.importFlow`, `notebook.list`, `notebook.menu`, `notebook.new`, `notebook.open`, `notebook.properties`, `notebook.reload`, `notebook.rename`, `notebook.restartKernel`, `notebook.runAll`, `notebook.save`, `notebook.saveAsProject`, `notebook.showCell`
- **options**: `options.cancel`, `options.resetAll`, `options.restoreLayout`
- **preview**: `preview.page`, `preview.pages`, `preview.print`, `preview.zoom`
- **procs**: `procs.list`, `procs.register`
- **program**: `program.analyze`, `program.analyzeBegin`, `program.analyzeCreate`, `program.analyzeFlow`, `program.copyHtml`, `program.editorOptions`, `program.embed`, `program.export`, `program.exportHtml`, `program.fold`, `program.outputData`, `program.recent`, `program.save`, `program.selectServer`, `program.split`
- **project**: `project.export`, `project.openNotebook`, `project.pick`
- **projectLog**: `projectLog.clear`, `projectLog.off`, `projectLog.on`
- **prompt**: `prompt.delete`, `prompt.set`
- **properties**: `properties.page`
- **query**: `query.addTable`, `query.deleteCondition`, `query.deleteJoin`, `query.join`, `query.joinTables`, `query.modify`, `query.page`, `query.removeTable`, `query.save`
- **report**: `report.new`
- **result**: `result.create`, `result.publish`, `result.sendTo`
- **resultExport**: `resultExport.finish`, `resultExport.page`, `resultExport.set`
- **risk**: `risk.connection`, `risk.signIn`, `risk.signOut`
- **servers**: `servers.copy`, `servers.cut`, `servers.delete`, `servers.paste`, `servers.properties`, `servers.rename`, `servers.select`, `servers.toggle`, `servers.useAsLibrary`
- **shared**: `shared.open`
- **styles**: `styles.add`, `styles.copy`, `styles.delete`, `styles.edit`, `styles.manage`, `styles.set`
- **tabulate**: `tabulate.pivot`, `tabulate.place`, `tabulate.properties`, `tabulate.redo`, `tabulate.remove`, `tabulate.stat`, `tabulate.undo`
- **task**: `task.allOptions`, `task.allOptions.edit`, `task.allOptions.preview`, `task.codeTemplate`, `task.customCode`, `task.details`, `task.filter`, `task.layout`, `task.log`, `task.page`, `task.previewCode`, `task.properties`, `task.selectData`, `task.storedProcess`, `task.template`, `task.variable`
- **taskProperties**: `taskProperties.page`
- **tasks**: `tasks.addTo`, `tasks.menu`
- **template**: `template.remove`
- **textFile**: `textFile.saveAs`
- **where**: `where.clear`
