import { defineStore } from "pinia";

import { getSettings, saveSettings } from "../api/settings";

export const useSettingsStore = defineStore("settings", {
  state: () => ({
    item: null,
    loading: false,
  }),
  actions: {
    async refresh() {
      this.loading = true;
      try {
        this.item = await getSettings();
      } finally {
        this.loading = false;
      }
    },
    async save(payload) {
      this.loading = true;
      try {
        this.item = await saveSettings(payload);
      } finally {
        this.loading = false;
      }
    },
  },
});
