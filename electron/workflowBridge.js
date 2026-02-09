const { spawn } = require("child_process");
const { resolve } = require("path");
const { EventEmitter } = require("events");

class WorkflowBridge extends EventEmitter {
  constructor({ python = "python", script = "tools/workflow.py" } = {}) {
    super();
    this.python = python;
    this.script = resolve(script);
    this.proc = null;
  }

  startWorkflow(args = []) {
    this.run(args);
    return true;
  }

  run(args = []) {
    if (this.proc) {
      throw new Error("workflow already running");
    }
    const cmdArgs = [this.script, ...args];
    this.proc = spawn(this.python, cmdArgs, {
      cwd: process.cwd(),
      env: { ...process.env },
    });

    this.proc.stdout.setEncoding("utf8");
    this.proc.stderr.setEncoding("utf8");

    let buffer = "";
    this.proc.stdout.on("data", (chunk) => {
      buffer += chunk;
      let boundary;
      while ((boundary = buffer.indexOf("\n")) >= 0) {
        const line = buffer.slice(0, boundary).trim();
        buffer = buffer.slice(boundary + 1);
        if (!line) continue;
        try {
          const event = JSON.parse(line);
          this.emit("workflow:event", event);
        } catch (err) {
          this.emit(
            "workflow:error",
            new Error(`malformed JSON event: ${err.message}`)
          );
        }
      }
    });

    this.proc.stderr.on("data", (chunk) => {
      this.emit("workflow:stderr", chunk.toString());
    });

    this.proc.on("close", (code) => {
      this.proc = null;
      this.emit("workflow:finished", code);
    });

    this.proc.on("error", (err) => this.emit("workflow:error", err));

    return this.proc;
  }

  cancelWorkflow(reason = "user_cancel") {
    if (this.proc) {
      this.emit("workflow:cancel", reason);
      this.proc.kill("SIGINT");
    }
  }
}

module.exports = WorkflowBridge;
