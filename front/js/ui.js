import { api } from "./api.js";

export function showToast(message, type = "info") {
  let container = document.getElementById("toast-container");
  if (!container) {
    container = document.createElement("div");
    container.id = "toast-container";
    container.setAttribute("aria-live", "polite");
    document.body.appendChild(container);
  }

  const toast = document.createElement("div");
  toast.className = `toast toast-${type}`;
  toast.textContent = message;
  container.appendChild(toast);

  requestAnimationFrame(() => toast.classList.add("show"));

  setTimeout(() => {
    toast.classList.remove("show");
    setTimeout(() => toast.remove(), 220);
  }, 3200);
}

export function parseAuthInfo(raw, fallbackLogin = "") {
  if (raw === null || raw === undefined || raw === false) {
    return { loggedIn: false, isAdmin: false, label: "", userId: null, role: "" };
  }

  // Если /who am i вернул просто ID (число или строку)
  if (typeof raw === "number" || typeof raw === "string") {
    const str = String(raw).trim();
    if (!str || str === "null" || str === "None" || str === "undefined") {
      return { loggedIn: false, isAdmin: false, label: "", userId: null, role: "" };
    }
    const login = fallbackLogin || "";
    const isAdmin = login.toLowerCase() === "super@gmail.com";
    return {
      loggedIn: true,
      isAdmin,
      label: login || `ID #${str}`,
      userId: str,
      role: isAdmin ? "admin" : "",
    };
  }

  if (typeof raw !== "object") {
    return { loggedIn: false, isAdmin: false, label: "", userId: null, role: "" };
  }

  const rawRole = raw.role ?? raw.user?.role ?? "";
  const role = String(rawRole).toLowerCase();

  const userId = raw.id ?? raw.user_id ?? raw.userID ?? raw.user?.id ?? null;
  const login =
    raw.login ||
    raw.email ||
    raw.username ||
    raw.user?.login ||
    raw.user?.email ||
    fallbackLogin ||
    "";

  const isAdmin = Boolean(
    raw.is_admin ||
    raw.isAdmin ||
    raw.admin ||
    raw.user?.is_admin ||
    raw.user?.isAdmin ||
    role === "admin" ||
    role === "administrator" ||
    login.toLowerCase() === "super@gmail.com"
  );

  const loggedIn = Boolean(userId !== null || login || role);
  const label = login || (userId !== null ? `ID #${userId}` : "");

  return { loggedIn, isAdmin, label, userId, role };
}

export function setSessionState(state) {
  if (state && state.loggedIn) {
    sessionStorage.setItem("auth_state", JSON.stringify(state));
  } else {
    sessionStorage.removeItem("auth_state");
  }
}

export async function getCurrentSessionState() {
  let cached = null;
  try {
    cached = JSON.parse(sessionStorage.getItem("auth_state") || "null");
  } catch {
    cached = null;
  }

  try {
    const info = await api.whoAmI();
    const parsed = parseAuthInfo(info, cached?.label || "");
    if (parsed.loggedIn) {
      const merged = {
        ...cached,
        ...parsed,
        isAdmin: parsed.isAdmin || Boolean(cached?.isAdmin),
        label: cached?.label || parsed.label || "",
      };
      setSessionState(merged);
      return merged;
    }
  } catch {
    // Если /who am i вернул ошибку (например, не авторизован) — проверяем кэш
  }

  if (cached && cached.loggedIn) {
    return cached;
  }

  return { loggedIn: false, isAdmin: false, label: "", userId: null, role: "" };
}

export async function renderNavbar(activePage = "index") {
  const nav = document.getElementById("navbar");
  if (!nav) {
    return { loggedIn: false, isAdmin: false, label: "", userId: null, role: "" };
  }

  let state = { loggedIn: false, isAdmin: false, label: "", userId: null, role: "" };
  try {
    state = await getCurrentSessionState();
  } catch {
    // Игнорируем ошибку, чтобы шапка всё равно отрисовалась
  }

  nav.innerHTML = `
    <div class="nav-inner">
      <div class="nav-links">
        <a class="nav-link ${activePage === "index" ? "active" : ""}" href="index.html">Публикации</a>
        ${state.isAdmin ? `<a class="nav-link ${activePage === "admin" ? "active" : ""}" href="admin.html">Админ-панель</a>` : ""}
      </div>
      <div class="nav-user">
        ${
          state.loggedIn
            ? `<span>${escapeHtml(state.label || "Пользователь")}${state.isAdmin ? " (admin)" : ""}</span>
               <button id="logout-btn" class="btn btn-secondary" type="button">Выйти</button>`
            : `<a class="nav-link ${activePage === "login" ? "active" : ""}" href="login.html">Войти</a>`
        }
      </div>
    </div>
  `;

  const logoutBtn = document.getElementById("logout-btn");
  if (logoutBtn) {
    logoutBtn.addEventListener("click", () => {
      setSessionState(null);
      showToast("Вы вышли из аккаунта", "info");
      window.location.href = "index.html";
    });
  }

  return state;
}

export function escapeHtml(str) {
  return String(str ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}
