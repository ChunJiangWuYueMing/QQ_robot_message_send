import { apiRequest } from "./http";

export function getSettings() {
  return apiRequest({
    url: "/settings",
    method: "get",
  });
}

export function saveSettings(payload) {
  return apiRequest({
    url: "/settings",
    method: "put",
    data: payload,
  });
}
