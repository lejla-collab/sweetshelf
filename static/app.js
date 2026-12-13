const cardsGrid = document.getElementById("cardsGrid");
const emptyState = document.getElementById("emptyState");
const dessertForm = document.getElementById("dessertForm");
const formError = document.getElementById("formError");
const filterTabs = document.getElementById("filterTabs");
const searchInput = document.getElementById("searchInput");
const totalCountEl = document.getElementById("totalCount");
const signatureCountEl = document.getElementById("signatureCount");

let activeStatus = "Все";
let searchQuery = "";

function statusBadgeClass(status) {
  if (status === "Отработано") return "status-done";
  if (status === "Фирменный") return "status-sig";
  return "status-plan";
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text || "";
  return div.innerHTML;
}

async function fetchDesserts() {
  const params = new URLSearchParams();
  if (activeStatus !== "Все") params.set("status", activeStatus);
  if (searchQuery.trim()) params.set("search", searchQuery.trim());

  const res = await fetch(`/api/desserts?${params.toString()}`);
  const items = await res.json();
  renderCards(items);
  updateStats();
}

async function updateStats() {
  const res = await fetch("/api/desserts");
  const all = await res.json();
  totalCountEl.textContent = all.length;
  signatureCountEl.textContent = all.filter((item) => item.status === "Фирменный").length;
}

function renderCards(items) {
  cardsGrid.innerHTML = "";
  if (!items.length) {
    emptyState.classList.remove("hidden");
    return;
  }
  emptyState.classList.add("hidden");

  items.forEach((item) => {
    const card = document.createElement("article");
    card.className = "card";
    card.innerHTML = `
      <div>
        <div class="card-top">
          <span class="card-id">ID #${item.id}</span>
          <span class="status-badge ${statusBadgeClass(item.status)}">${escapeHtml(item.status)}</span>
        </div>
        <h3>${escapeHtml(item.title)}</h3>
        <div class="meta-tags">
          <span class="tag">${escapeHtml(item.category)}</span>
          <span class="tag">⏱ ${item.prep_minutes} мин</span>
          <span class="tag">${escapeHtml(item.difficulty)}</span>
        </div>
        <p class="card-notes">${item.notes ? escapeHtml(item.notes) : "Без дополнительных заметок"}</p>
      </div>
      <div class="card-actions">
        <select class="status-select" aria-label="Изменить статус" data-id="${item.id}">
          <option value="В планах" ${item.status === "В планах" ? "selected" : ""}>В планах</option>
          <option value="Отработано" ${item.status === "Отработано" ? "selected" : ""}>Отработано</option>
          <option value="Фирменный" ${item.status === "Фирменный" ? "selected" : ""}>Фирменный</option>
        </select>
        <button class="btn-delete" data-id="${item.id}" title="Удалить десерт">Удалить</button>
      </div>
    `;
    cardsGrid.appendChild(card);
  });
}

dessertForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  formError.classList.add("hidden");

  const payload = {
    title: document.getElementById("title").value,
    category: document.getElementById("category").value,
    prep_minutes: Number(document.getElementById("prep_minutes").value),
    difficulty: document.getElementById("difficulty").value,
    status: document.getElementById("status").value,
    notes: document.getElementById("notes").value,
  };

  const res = await fetch("/api/desserts", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const err = await res.json();
    const msg = err.detail?.[0]?.msg || "Проверьте правильность заполнения полей (название от 2 символов, время > 0).";
    formError.textContent = msg;
    formError.classList.remove("hidden");
    return;
  }

  dessertForm.reset();
  document.getElementById("prep_minutes").value = 60;
  document.getElementById("difficulty").value = "Средняя";
  await fetchDesserts();
});

cardsGrid.addEventListener("change", async (e) => {
  if (!e.target.classList.contains("status-select")) return;
  const id = e.target.dataset.id;
  const status = e.target.value;

  await fetch(`/api/desserts/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status }),
  });
  await fetchDesserts();
});

cardsGrid.addEventListener("click", async (e) => {
  if (!e.target.classList.contains("btn-delete")) return;
  const id = e.target.dataset.id;

  await fetch(`/api/desserts/${id}`, { method: "DELETE" });
  await fetchDesserts();
});

filterTabs.addEventListener("click", (e) => {
  if (!e.target.classList.contains("tab")) return;
  document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
  e.target.classList.add("active");
  activeStatus = e.target.dataset.status;
  fetchDesserts();
});

searchInput.addEventListener("input", (e) => {
  searchQuery = e.target.value;
  fetchDesserts();
});

fetchDesserts();
