import { defineStore } from "pinia";

import { createContact, listContacts, removeContact, updateContact } from "../api/contacts";

export const useContactsStore = defineStore("contacts", {
  state: () => ({
    items: [],
    loading: false,
  }),
  actions: {
    async refresh(filters = {}) {
      this.loading = true;
      try {
        const response = await listContacts(filters);
        this.items = response.items;
      } finally {
        this.loading = false;
      }
    },
    async save(contact) {
      const payload = {
        qq_nickname: contact.qq_nickname,
        remark_name: contact.remark_name || null,
        unique_code: contact.unique_code || null,
        group_tag: contact.group_tag || null,
        enabled: contact.enabled !== false,
      };

      if (contact.id) {
        await updateContact(contact.id, payload);
      } else {
        await createContact(payload);
      }
      await this.refresh();
    },
    async remove(contactId) {
      await removeContact(contactId);
      await this.refresh();
    },
  },
});
