import { apiRequest, toQuery } from "./http";

export function listContacts(filters = {}) {
  return apiRequest({
    url: "/contacts",
    method: "get",
    params: toQuery(filters),
  });
}

export function createContact(payload) {
  return apiRequest({
    url: "/contacts",
    method: "post",
    data: payload,
  });
}

export function updateContact(contactId, payload) {
  return apiRequest({
    url: `/contacts/${contactId}`,
    method: "put",
    data: payload,
  });
}

export function removeContact(contactId) {
  return apiRequest({
    url: `/contacts/${contactId}`,
    method: "delete",
  });
}
