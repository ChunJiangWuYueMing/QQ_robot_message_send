import axios from "axios";

import { getApiBasePath, getBasicAuthHeader, loadAuthConfig } from "../stores/auth";

export function createApiClient() {
  const config = loadAuthConfig();
  return axios.create({
    baseURL: getApiBasePath(config),
    headers: {
      Authorization: getBasicAuthHeader(config),
    },
    timeout: 15000,
  });
}

export async function apiRequest(config) {
  const client = createApiClient();
  const response = await client.request(config);
  return response.data;
}

export async function apiDownload(config, filenamePrefix) {
  const client = createApiClient();
  const response = await client.request({
    ...config,
    responseType: "blob",
  });

  const blob = new Blob([response.data]);
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement("a");
  const disposition = response.headers["content-disposition"];
  const fallbackName = `${filenamePrefix}-${new Date().toISOString().slice(0, 10)}.xlsx`;
  const matched = disposition?.match(/filename="(.+)"/);
  link.href = url;
  link.download = matched?.[1] || fallbackName;
  link.click();
  window.URL.revokeObjectURL(url);
}

export function toQuery(params) {
  return Object.fromEntries(
    Object.entries(params).filter(([, value]) => value !== "" && value !== null && value !== undefined),
  );
}
