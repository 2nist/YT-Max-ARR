import type { WorkflowEventPayload } from "@/global";

const workflowApi = typeof window !== "undefined" ? window.workflow : undefined;

const noop = () => {};

export const startWorkflow = (args: string[] = []) => {
  if (!workflowApi) {
    return Promise.reject(new Error("Workflow bridge unavailable"));
  }
  return workflowApi.start(args);
};

export const cancelWorkflow = () => workflowApi?.cancel?.();

export const onWorkflowEvent = (callback: (payload: WorkflowEventPayload) => void) => {
  if (!workflowApi) {
    return noop;
  }
  return workflowApi.onEvent(callback);
};

export const onWorkflowFinished = (callback: (code: number) => void) => {
  if (!workflowApi) {
    return noop;
  }
  return workflowApi.onFinished(callback);
};

export const onWorkflowError = (callback: (error: string) => void) => {
  if (!workflowApi) {
    return noop;
  }
  return workflowApi.onError(callback);
};

export const onWorkflowCancel = (callback: (reason: string) => void) => {
  if (!workflowApi) {
    return noop;
  }
  return workflowApi.onCancel(callback);
};
