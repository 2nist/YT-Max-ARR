const { contextBridge, ipcRenderer } = require("electron");

const createListener = (channel, callback) => {
  const listener = (_, payload) => callback(payload);
  ipcRenderer.on(channel, listener);
  return () => ipcRenderer.removeListener(channel, listener);
};

contextBridge.exposeInMainWorld("workflow", {
  start: (args = []) => ipcRenderer.invoke("workflow:start", args),
  cancel: () => ipcRenderer.invoke("workflow:cancel"),
  onEvent: (callback) => createListener("workflow:event", callback),
  onStdErr: (callback) => createListener("workflow:stderr", callback),
  onFinished: (callback) => createListener("workflow:finished", callback),
  onError: (callback) => createListener("workflow:error", callback),
  onCancel: (callback) => createListener("workflow:cancel", callback),
});
