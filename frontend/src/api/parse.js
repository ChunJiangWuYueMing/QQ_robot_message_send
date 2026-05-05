import { apiRequest, createApiClient } from "./http";

export function parseText(payload) {
  return apiRequest({
    url: "/parse/text",
    method: "post",
    data: payload,
  });
}

export async function parseImage(file) {
  const form = new FormData();
  form.append("file", file);
  const client = createApiClient();
  const response = await client.post("/parse/image", form, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });
  return response.data;
}
