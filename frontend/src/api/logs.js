import { apiRequest, toQuery } from "./http";

export function listLogs(filters = {}) {
  return apiRequest({
    url: "/logs",
    method: "get",
    params: toQuery(filters),
  });
}
