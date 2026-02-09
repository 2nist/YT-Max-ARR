import { useEffect, useState } from "react";
import Timeline from "./components/Timeline";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
  CardFooter,
} from "@/components/ui/card";
import { Moon, Sun } from "lucide-react";
import {
  startWorkflow,
  cancelWorkflow,
  onWorkflowEvent,
  onWorkflowFinished,
  onWorkflowCancel,
  onWorkflowError,
} from "@/lib/workflow";

const defaultSegments = [
  { start: 0.0, end: 1.408, label: "N" },
  { start: 1.408, end: 12.5, label: "E:7" },
  { start: 12.5, end: 16.0, label: "F#:7" },
  { start: 16.0, end: 18.5, label: "A:maj" },
  { start: 18.5, end: 21.0, label: "G:maj" },
  { start: 21.0, end: 24.2, label: "E:min7" },
];

export default function App() {
  const [isDark, setIsDark] = useState(true);
  const [segments, setSegments] = useState(defaultSegments);
  const [status, setStatus] = useState("idle");
  const [errorMessage, setErrorMessage] = useState("");

  useEffect(() => {
    document.documentElement.classList.toggle("dark", isDark);
  }, [isDark]);

  useEffect(() => {
    const unsubEvent = onWorkflowEvent((event) => {
      if (Array.isArray(event.segments) && event.segments.length) {
        setSegments(event.segments);
      }
    });
    const unsubFinished = onWorkflowFinished(() => {
      setStatus("idle");
      setErrorMessage("");
    });
    const unsubCancel = onWorkflowCancel(() => setStatus("idle"));
    const unsubError = onWorkflowError((error) => {
      setErrorMessage(typeof error === "string" ? error : "Unexpected error");
      setStatus("error");
    });
    return () => {
      unsubEvent();
      unsubFinished();
      unsubCancel();
      unsubError();
    };
  }, []);

  const handleLaunch = async () => {
    setErrorMessage("");
    setStatus("starting");
    try {
      await startWorkflow();
      setStatus("running");
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Unable to launch workflow");
      setStatus("error");
    }
  };

  const handleCancel = () => {
    cancelWorkflow();
    setStatus("idle");
  };

  const totalDuration = segments.length ? segments[segments.length - 1].end : 0;

  const statusLabel = {
    idle: "Idle",
    starting: "Starting workflow…",
    running: "Streaming events",
    error: "Error encountered",
  }[status] ?? "Idle";

  return (
    <main className="app-shell">
      <Card className="space-y-4 border border-border/60 bg-card/80 p-6 shadow-base">
        <CardHeader className="p-0 space-y-4">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <p className="eyebrow">Workflow preview</p>
              <CardTitle className="text-4xl font-semibold leading-tight">
                Chord timeline
              </CardTitle>
              <CardDescription className="text-base text-muted-foreground/80">
                Sample events streamed from tools/electron_service.py will paint this
                timeline once the WorkflowBridge starts emitting progress.
              </CardDescription>
            </div>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setIsDark((prev) => !prev)}
              className="gap-2"
            >
              {isDark ? (
                <Sun className="h-4 w-4" />
              ) : (
                <Moon className="h-4 w-4" />
              )}
              {isDark ? "Light mode" : "Dark mode"}
            </Button>
          </div>
        </CardHeader>
        <CardContent className="p-0 pt-2">
          <div className="flex flex-wrap items-center justify-between gap-3 text-sm text-muted-foreground/80">
            <span className="rounded-full border border-input px-3 py-1 text-xs uppercase tracking-[0.3em]">
              Live view
            </span>
            <span>
              {segments.length} segments · {totalDuration.toFixed(2)}s total
            </span>
          </div>
          <p className="text-xs font-medium text-muted-foreground/80">
            Status: {statusLabel}
            {errorMessage ? ` • ${errorMessage}` : ""}
          </p>
        </CardContent>
        <CardFooter className="flex flex-wrap justify-between gap-3 px-0 pt-0">
          <p className="text-xs text-muted-foreground/70">
            Listening for WorkflowBridge events via the Electron renderer bridge.
          </p>
          <div className="flex gap-2">
            <Button variant="outline" size="sm" onClick={handleLaunch} disabled={status === "running"}>
              Launch workflow
            </Button>
            <Button variant="ghost" size="sm" onClick={handleCancel} disabled={status !== "running"}>
              Cancel
            </Button>
          </div>
        </CardFooter>
      </Card>
      <Timeline segments={segments} />
    </main>
  );
}