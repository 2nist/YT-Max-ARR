# Electron Workflow Bridge

`WorkflowBridge` is a small Node helper that lets the Electron main process spawn `tools/workflow.py` via `child_process`, stream the newline-delimited JSON events emitted by `tools/electron_service.py`, and route them into the renderer (via `ipcMain` or similar).

## Usage

```js
const { app, ipcMain } = require("electron");
const { WorkflowBridge } = require("./workflowBridge");

let bridge;
ipcMain.handle("workflow:start", async (_, args) => {
  bridge = new WorkflowBridge({ python: path.join(app.getPath("exe"), "../../.venv/bin/python") });
  bridge.on("event", (event) => {
    mainWindow.webContents.send("workflow:event", event);
  });
  bridge.on("stderr", (chunk) => console.error(chunk));
  bridge.on("error", (err) => mainWindow.webContents.send("workflow:error", { message: err.message }));
  bridge.run(["--url", args.url, "--out", args.out]);
});

ipcMain.handle("workflow:cancel", () => bridge?.cancel());
``` 

The renderer can listen for `workflow:event` messages and render the timeline/lyrics accordingly. When styling components or the timeline display, reference `Shared/cssguide.css` for the Tailwind palette, typography, and shadows you want to reuse.
