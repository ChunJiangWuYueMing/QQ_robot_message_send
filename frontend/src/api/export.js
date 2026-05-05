import { apiDownload, toQuery } from "./http";

export function exportSendLogs(filters = {}) {
  return apiDownload(
    {
      url: "/export/send-logs",
      method: "get",
      params: toQuery(filters),
    },
    "send-logs",
  );
}

export function exportStats(filters = {}) {
  return apiDownload(
    {
      url: "/export/stats",
      method: "get",
      params: toQuery(filters),
    },
    "stats",
  );
}
