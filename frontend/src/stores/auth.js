import { defineStore } from "pinia";

export const AUTH_STORAGE_KEY = "qq-scheduler-auth";

const defaults = {
  apiBaseUrl: "http://127.0.0.1:8000",
  apiPrefix: "/api",
  username: "admin",
  password: "admin",
};

export function loadAuthConfig() {
  if (typeof window === "undefined") {
    return { ...defaults };
  }

  const raw = window.localStorage.getItem(AUTH_STORAGE_KEY);
  if (!raw) {
    return { ...defaults };
  }

  try {
    return { ...defaults, ...JSON.parse(raw) };
  } catch {
    return { ...defaults };
  }
}

function persistAuthConfig(config) {
  if (typeof window === "undefined") {
    return;
  }
  window.localStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify(config));
}

export function getBasicAuthHeader(config = loadAuthConfig()) {
  const token = window.btoa(`${config.username}:${config.password}`);
  return `Basic ${token}`;
}

export function getApiBasePath(config = loadAuthConfig()) {
  return `${config.apiBaseUrl.replace(/\/$/, "")}${config.apiPrefix}`;
}

export const useAuthStore = defineStore("auth", {
  state: () => loadAuthConfig(),
  getters: {
    apiBasePath: (state) => getApiBasePath(state),
    basicAuthHeader: (state) => getBasicAuthHeader(state),
  },
  actions: {
    updateConfig(payload) {
      Object.assign(this, payload);
      persistAuthConfig({
        apiBaseUrl: this.apiBaseUrl,
        apiPrefix: this.apiPrefix,
        username: this.username,
        password: this.password,
      });
    },
    resetConfig() {
      this.updateConfig(defaults);
    },
  },
});
