const API_BASE = "http://localhost:8000";

async function request(path, { method = "GET", params = null, body = null } = {}) {
  const url = new URL(path, window.location.origin);

  if (params) {
    for (const [key, value] of Object.entries(params)) {
      if (value !== undefined && value !== null && value !== "") {
        url.searchParams.set(key, String(value));
      }
    }
  }

  const options = {
    method,
    credentials: "include",
    headers: {},
  };

  if (body !== null && body !== undefined) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }

  const response = await fetch(url.pathname + url.search, options);
  const text = await response.text();

  let data;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = text;
  }

  if (!response.ok) {
    const detail = data && typeof data === "object" && data.detail
      ? JSON.stringify(data.detail)
      : (typeof data === "string" ? data : `HTTP ${response.status}`);
    throw new Error(detail);
  }

  return data;
}

const api = {
  login(login, password) {
    return request("/login", { method: "GET", params: { login, password } });
  },
  register(userPayload) {
    return request("/new account", { method: "POST", body: userPayload });
  },
  whoAmI() {
    return request("/who am i", { method: "GET" });
  },
  migrate() {
    return request("/migrations", { method: "GET" });
  },
  getPublications() {
    return request("/publications", { method: "GET" });
  },
  createPublication(pubPayload) {
    return request("/publications", { method: "POST", body: pubPayload });
  },
  updatePublication(id, pubPayload) {
    return request(`/publication/${id}`, { method: "PUT", params: { pub_id: id }, body: pubPayload });
  },
  adminUpdatePublication(id, pubPayload) {
    return request(`/publications/${id}`, { method: "PUT", params: { pub_id: id }, body: pubPayload });
  },
  deletePublication(id) {
    return request(`/publications/${id}`, { method: "DELETE", params: { pub_id: id } });
  },
  adminDeletePublication(id) {
    return request(`/publication/${id}`, { method: "DELETE", params: { pub_id: id } });
  },
  buyPublication(id) {
    return request(`/buy/${id}`, { method: "PUT", params: { pub_id: id } });
  },
  banUser(userId) {
    return request(`/ban/${userId}`, { method: "PUT", params: { user_id: userId } });
  },
  getComments(pubId) {
    return request("/comment", { method: "GET", params: { pub_id: pubId } });
  },
  addComment(pubId, commentPayload) {
    return request("/comment", { method: "POST", params: { pub_id: pubId }, body: commentPayload });
  },
};
