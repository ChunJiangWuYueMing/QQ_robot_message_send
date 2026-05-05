import { apiRequest, toQuery } from "./http";

export function listTasks(filters = {}) {
  return apiRequest({
    url: "/tasks",
    method: "get",
    params: toQuery(filters),
  });
}

export function createTask(payload) {
  return apiRequest({
    url: "/tasks",
    method: "post",
    data: payload,
  });
}

export function submitAudit(taskId, payload) {
  return apiRequest({
    url: `/tasks/${taskId}/submit-audit`,
    method: "post",
    data: payload,
  });
}

export function approveTask(taskId, payload) {
  return apiRequest({
    url: `/tasks/${taskId}/approve`,
    method: "post",
    data: payload,
  });
}

export function rejectTask(taskId, payload) {
  return apiRequest({
    url: `/tasks/${taskId}/reject`,
    method: "post",
    data: payload,
  });
}

export function executeTaskNow(taskId) {
  return apiRequest({
    url: `/tasks/${taskId}/execute-now`,
    method: "post",
  });
}
