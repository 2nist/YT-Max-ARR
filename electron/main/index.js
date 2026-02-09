const { app, BrowserWindow, ipcMain } = require("electron");
const path = require("path");
const WorkflowBridge = require("../workflowBridge");
const bridge = new WorkflowBridge({ ipcMain });

let mainWindow;

const relayWorkflowEvent = (channel) => {
  bridge.on(channel, (payload) => {
    if (mainWindow?.webContents) {
      mainWindow.webContents.send(channel, payload);
    }
  });
};

[
  "workflow:event",
  "workflow:stderr",
  "workflow:finished",
  "workflow:error",
  "workflow:cancel",
].forEach(relayWorkflowEvent);

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 900,
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      preload: path.join(__dirname, "preload.js"),
    },
  });

  if (process.env.ELECTRON_START_URL) {
    mainWindow.loadURL(process.env.ELECTRON_START_URL);
  } else {
    const indexPath = path.join(__dirname, "../dist/index.html");
    mainWindow.loadFile(indexPath);
  }

  // Open dev tools for debugging
  mainWindow.webContents.openDevTools();

}

app.whenReady().then(() => {
  createWindow();

  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") {
    app.quit();
  }
});

ipcMain.handle("workflow:start", async (_, args) => {
  return bridge.startWorkflow(args);
});

ipcMain.handle("workflow:cancel", async (_, args) => {
  return bridge.cancelWorkflow(args);
});