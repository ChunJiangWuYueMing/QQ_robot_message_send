import { apiRequest, toQuery } from "./http";

export function getStatsOverview(filters = {}) {
  return apiRequest({
    url: "/stats/overview",
    method: "get",
    params: toQuery(filters),
  });
}
