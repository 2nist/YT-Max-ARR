export interface WorkflowEventPayload {
  type?: string;
  segments?: Array<{ start: number; end: number; label: string }>;
  [key: string]: unknown;
}

export interface WorkflowAPI {
  start(args?: string[]): Promise<unknown>;
  cancel(): Promise<unknown>;
  onEvent(callback: (payload: WorkflowEventPayload) => void): () => void;
  onStdErr(callback: (line: string) => void): () => void;
  onFinished(callback: (code: number) => void): () => void;
  onError(callback: (error: string) => void): () => void;
  onCancel(callback: (reason: string) => void): () => void;
}

declare global {
  interface Window {
    workflow?: WorkflowAPI;
  }
}

export {};
