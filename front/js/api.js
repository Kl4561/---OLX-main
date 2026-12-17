const API_BASE = "";

export function extractErrorMessage(errData, fallback = "Ошибка запроса") {
  if (!errData) return fallback;
  if (typeof errData.detail === "string") return errData.detail;
  if (Array.isArray(errData.detail) && errData.detail.length > 0) {
    return errData.detail.map((d) => d.msg || JSON.stringify(d)).join("; ");
  }
  if (typeof errData.message === "string") return errData.message;
  return fallback;
}

export async function apiRequest(path, { method = "GET", query = null, body = null } = {}) {
  const url = new URL(API_BASE + path, window.location.origin);
  if (query) {
    Object.entries(query).forEach(([k, v]) => {
      if (v !== undefined && v !== null) url.searchParams.set(k, String(v));
    });
  }

  const options = {
    method,
    credentials: "include",
    headers: {},
  };

  if (body !== null) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }

  const res = await fetch(url.toString(), options);
  let data = null;
  const text = await res.text();
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = { detail: text };
    }
  }

  if (!res.ok) {
    throw new Error(extractErrorMessage(data, `HTTP ${res.status}`));
  }

  return data;
}

export const api = {
  login: (login, password) => apiRequest("/login", { method: "POST", body: { login, password } }),
  register: (login, password) => apiRequest("/new account", { method: "POST", body: { login, password } }),
  whoAmI: () => apiRequest("/who am i", { method: "GET" }),
  getPublications: () => apiRequest("/publications", { method: "GET" }),
  createPublication: (payload) => apiRequest("/publications", { method: "POST", body: payload }),
  deletePublication: (id) =>
    apiRequest(`/publications/${id}`, { method: "DELETE", query: { pub_id: id } }),
  updatePublication: (id, payload) =>
    apiRequest(`/publications/${id}`, { method: "PUT", query: { pub_id: id }, body: payload }),
  buyPublication: (id) => apiRequest(`/buy/${id}`, { method: "PUT", query: { pub_id: id } }),
  getComments: (pubId) => apiRequest("/comment", { method: "GET", query: { pub_id: pubId } }),
  addComment: (pubId, comment) =>
    apiRequest("/comment", { method: "POST", query: { pub_id: pubId }, body: { comment } }),
  banUser: (userId) => apiRequest(`/ban/${userId}`, { method: "PUT", query: { user_id: userId } }),
};
