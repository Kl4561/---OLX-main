const page = document.body.dataset.page;

const state = {
  publications: [],
};

const els = {
  currentUserBadge: document.getElementById("currentUserBadge"),
  refreshWhoBtn: document.getElementById("refreshWhoBtn"),
  consoleLog: document.getElementById("consoleLog"),

  // Логин / регистрация
  loginForm: document.getElementById("loginForm"),
  registerForm: document.getElementById("registerForm"),

  // Публикации
  createPubForm: document.getElementById("createPubForm"),
  pubAvailable: document.getElementById("pubAvailable"),
  reloadPubsBtn: document.getElementById("reloadPubsBtn"),
  publicationsList: document.getElementById("publicationsList"),
  editPubModal: document.getElementById("editPubModal"),
  editPubForm: document.getElementById("editPubForm"),
  closeEditModalBtn: document.getElementById("closeEditModalBtn"),
  editPubId: document.getElementById("editPubId"),
  editPubIdLabel: document.getElementById("editPubIdLabel"),
  editPubName: document.getElementById("editPubName"),
  editPubContact: document.getElementById("editPubContact"),
  editPubImage: document.getElementById("editPubImage"),
  editPubDescription: document.getElementById("editPubDescription"),
  editPubAvailable: document.getElementById("editPubAvailable"),

  // Админ-панель
  migrateBtn: document.getElementById("migrateBtn"),
  banForm: document.getElementById("banForm"),
  banUserIdInput: document.getElementById("banUserIdInput"),
  adminDeleteForm: document.getElementById("adminDeleteForm"),
  adminDeletePubIdInput: document.getElementById("adminDeletePubIdInput"),
  adminUpdateForm: document.getElementById("adminUpdateForm"),
  adminPubId: document.getElementById("adminPubId"),
  adminPubName: document.getElementById("adminPubName"),
  adminPubContact: document.getElementById("adminPubContact"),
  adminPubImage: document.getElementById("adminPubImage"),
  adminPubDescription: document.getElementById("adminPubDescription"),
  adminPubAvailable: document.getElementById("adminPubAvailable"),
};

function logMessage(label, payload) {
  if (!els.consoleLog) return;
  const time = new Date().toLocaleTimeString("ru-RU");
  const formatted = typeof payload === "string" ? payload : JSON.stringify(payload, null, 2);
  els.consoleLog.textContent = `[${time}] ${label}:\n${formatted}`;
}

function extractPubId(pub, fallbackIndex) {
  return pub?.id ?? pub?.pub_id ?? pub?._id ?? fallbackIndex + 1;
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function refreshWhoAmI() {
  if (!els.currentUserBadge) return;
  try {
    const res = await api.whoAmI();
    const rawValue = typeof res === "object" && res !== null
      ? JSON.stringify(res)
      : String(res);

    els.currentUserBadge.textContent = `/who am i: ${rawValue}`;
    els.currentUserBadge.classList.add("badge--active");
    logMessage("GET /who am i", res);
  } catch (err) {
    els.currentUserBadge.textContent = `/who am i: ошибка`;
    els.currentUserBadge.classList.remove("badge--active");
    logMessage("Ошибка /who am i", err.message);
  }
}

if (els.refreshWhoBtn) {
  els.refreshWhoBtn.addEventListener("click", refreshWhoAmI);
}

// --- Страница логина ---
if (els.loginForm) {
  els.loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(els.loginForm);
    try {
      const res = await api.login(fd.get("login"), fd.get("password"));
      logMessage("GET /login", res);
      await refreshWhoAmI();
    } catch (err) {
      logMessage("Ошибка /login", err.message);
    }
  });
}

// --- Страница регистрации ---
if (els.registerForm) {
  els.registerForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(els.registerForm);
    const payload = {
      login: fd.get("login"),
      password: fd.get("password"),
    };
    try {
      const res = await api.register(payload);
      logMessage("POST /new account", res);
      els.registerForm.reset();
    } catch (err) {
      logMessage("Ошибка /new account", err.message);
    }
  });
}

// --- Страница публикаций ---
async function loadPublications() {
  if (!els.publicationsList) return;
  try {
    const data = await api.getPublications();
    state.publications = Array.isArray(data) ? data : (data?.items ?? data?.publications ?? []);
    renderPublications();
    logMessage("GET /publications", { count: state.publications.length });
  } catch (err) {
    els.publicationsList.innerHTML = `<p class="empty-state">Ошибка GET /publications: ${escapeHtml(err.message)}</p>`;
    logMessage("Ошибка GET /publications", err.message);
  }
}

function renderPublications() {
  if (!els.publicationsList) return;
  if (!state.publications.length) {
    els.publicationsList.innerHTML = `<p class="empty-state">Список пуст.</p>`;
    return;
  }

  els.publicationsList.innerHTML = state.publications
    .map((pub, idx) => {
      const id = extractPubId(pub, idx);
      const availableRaw = String(pub.isAvailable);

      return `
        <article class="pub-card" data-pub-id="${escapeHtml(id)}">
          <div class="pub-card__top">
            <img class="pub-card__img" src="${escapeHtml(pub.image)}" alt="${escapeHtml(pub.name)}" />
            <div>
              <h3 class="pub-card__title">#${escapeHtml(id)} — ${escapeHtml(pub.name)}</h3>
              <div class="pub-card__meta">
                <span class="status-pill">isAvailable: ${escapeHtml(availableRaw)}</span>
                <span>contact: ${escapeHtml(pub.contact)}</span>
              </div>
              <p class="empty-state">${escapeHtml(pub.description)}</p>
            </div>
          </div>

          <div class="pub-card__actions">
            <button class="btn btn--primary btn--sm" data-action="buy" data-id="${escapeHtml(id)}" type="button">Купить (/buy/{id})</button>
            <button class="btn btn--secondary btn--sm" data-action="edit" data-id="${escapeHtml(id)}" type="button">Изменить</button>
            <button class="btn btn--danger btn--sm" data-action="delete" data-id="${escapeHtml(id)}" type="button">Удалить (/publications/{id})</button>
            <button class="btn btn--ghost btn--sm" data-action="load-comments" data-id="${escapeHtml(id)}" type="button">Комменты</button>
          </div>

          <div class="comments-box">
            <ul class="comments-list" id="comments-list-${escapeHtml(id)}"></ul>
            <form class="comment-form" data-comment-form="${escapeHtml(id)}">
              <input type="text" name="comment" placeholder="comment" />
              <button class="btn btn--secondary btn--sm" type="submit">Отправить</button>
            </form>
          </div>
        </article>
      `;
    })
    .join("");
}

function openEditModal(pubId) {
  if (!els.editPubModal) return;
  const pub = state.publications.find((item, i) => String(extractPubId(item, i)) === String(pubId));
  if (!pub) return;

  els.editPubId.value = pubId;
  els.editPubIdLabel.textContent = pubId;
  els.editPubName.value = pub.name ?? "";
  els.editPubContact.value = pub.contact ?? "";
  els.editPubImage.value = pub.image ?? "";
  els.editPubDescription.value = pub.description ?? "";
  els.editPubAvailable.checked = Boolean(pub.isAvailable);
  els.editPubModal.showModal();
}

function getEditFormPayload() {
  return {
    name: els.editPubName.value,
    contact: els.editPubContact.value,
    image: els.editPubImage.value,
    description: els.editPubDescription.value,
    isAvailable: els.editPubAvailable.checked,
  };
}

async function renderCommentsForPub(pubId) {
  const listEl = document.getElementById(`comments-list-${pubId}`);
  if (!listEl) return;

  try {
    const res = await api.getComments(pubId);
    const items = Array.isArray(res) ? res : (res?.comments ?? res?.items ?? (res ? [res] : []));

    if (!items.length) {
      listEl.innerHTML = `<li class="empty-state">Нет данных.</li>`;
      return;
    }

    listEl.innerHTML = items
      .map((c) => {
        const text = typeof c === "string" ? c : (c.comment ?? c.text ?? JSON.stringify(c));
        return `<li>${escapeHtml(text)}</li>`;
      })
      .join("");

    logMessage(`GET /comment?pub_id=${pubId}`, res);
  } catch (err) {
    listEl.innerHTML = `<li class="empty-state">Ошибка: ${escapeHtml(err.message)}</li>`;
    logMessage(`Ошибка GET /comment?pub_id=${pubId}`, err.message);
  }
}

if (els.reloadPubsBtn) {
  els.reloadPubsBtn.addEventListener("click", loadPublications);
}

if (els.createPubForm) {
  els.createPubForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(els.createPubForm);
    const payload = {
      name: fd.get("name"),
      contact: fd.get("contact"),
      image: fd.get("image"),
      description: fd.get("description"),
      isAvailable: true,
    };
    try {
      const res = await api.createPublication(payload);
      logMessage("POST /publications", res);
      els.createPubForm.reset();
      await loadPublications();
    } catch (err) {
      logMessage("Ошибка POST /publications", err.message);
    }
  });
}

if (els.closeEditModalBtn && els.editPubModal) {
  els.closeEditModalBtn.addEventListener("click", () => els.editPubModal.close());
}

if (els.editPubForm) {
  els.editPubForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const pubId = els.editPubId.value;
    try {
      const res = await api.updatePublication(pubId, getEditFormPayload());
      logMessage(`PUT /publication/${pubId}`, res);
      els.editPubModal.close();
      await loadPublications();
    } catch (err) {
      logMessage(`Ошибка PUT /publication/${pubId}`, err.message);
    }
  });
}

if (els.publicationsList) {
  els.publicationsList.addEventListener("click", async (e) => {
    const btn = e.target.closest("button[data-action]");
    if (!btn) return;

    const action = btn.dataset.action;
    const pubId = btn.dataset.id;

    try {
      if (action === "buy") {
        const res = await api.buyPublication(pubId);
        logMessage(`PUT /buy/${pubId}`, res);
        await loadPublications();
      } else if (action === "edit") {
        openEditModal(pubId);
      } else if (action === "delete") {
        const res = await api.deletePublication(pubId);
        logMessage(`DELETE /publications/${pubId}`, res);
        await loadPublications();
      } else if (action === "load-comments") {
        await renderCommentsForPub(pubId);
      }
    } catch (err) {
      logMessage(`Ошибка (${action} #${pubId})`, err.message);
    }
  });

  els.publicationsList.addEventListener("submit", async (e) => {
    const form = e.target.closest("form[data-comment-form]");
    if (!form) return;

    e.preventDefault();
    const pubId = form.dataset.commentForm;
    const input = form.querySelector('input[name="comment"]');

    try {
      const res = await api.addComment(pubId, { comment: input.value });
      logMessage(`POST /comment?pub_id=${pubId}`, res);
      input.value = "";
      await renderCommentsForPub(pubId);
    } catch (err) {
      logMessage(`Ошибка POST /comment?pub_id=${pubId}`, err.message);
    }
  });
}

// --- Страница админ-панели ---
if (els.migrateBtn) {
  els.migrateBtn.addEventListener("click", async () => {
    try {
      const res = await api.migrate();
      logMessage("GET /migrations", res);
    } catch (err) {
      logMessage("Ошибка /migrations", err.message);
    }
  });
}

if (els.banForm) {
  els.banForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const userId = els.banUserIdInput.value;
    try {
      const res = await api.banUser(userId);
      logMessage(`PUT /ban/${userId}`, res);
      els.banForm.reset();
    } catch (err) {
      logMessage(`Ошибка /ban/${userId}`, err.message);
    }
  });
}

if (els.adminDeleteForm) {
  els.adminDeleteForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const pubId = els.adminDeletePubIdInput.value;
    try {
      const res = await api.adminDeletePublication(pubId);
      logMessage(`DELETE /publication/${pubId}`, res);
      els.adminDeleteForm.reset();
    } catch (err) {
      logMessage(`Ошибка DELETE /publication/${pubId}`, err.message);
    }
  });
}

if (els.adminUpdateForm) {
  els.adminUpdateForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const pubId = els.adminPubId.value;
    const payload = {
      name: els.adminPubName.value,
      contact: els.adminPubContact.value,
      image: els.adminPubImage.value,
      description: els.adminPubDescription.value,
      isAvailable: els.adminPubAvailable.checked,
    };
    try {
      const res = await api.adminUpdatePublication(pubId, payload);
      logMessage(`PUT /publications/${pubId}`, res);
    } catch (err) {
      logMessage(`Ошибка PUT /publications/${pubId}`, err.message);
    }
  });
}

(async function init() {
  await refreshWhoAmI();
  if (page === "publications") {
    await loadPublications();
  }
})();
