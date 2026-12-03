/* FacultyHub – shared helpers (API calls, auth guard, page shell, toasts) */

class ApiError extends Error {
  constructor(message, status, data) {
    super(message);
    this.status = status;
    this.data = data;
  }
}

/* Core request helper. Relative URLs only; session cookie is sent automatically. */
async function apiRequest(path, method = "GET", body) {
  const options = { method, credentials: "include", headers: {} };
  if (body !== undefined) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }
  let res;
  try {
    res = await fetch(path, options);
  } catch (err) {
    throw new ApiError("Cannot reach the server. Check that the Flask app is running.", 0);
  }
  let data = null;
  try { data = await res.json(); } catch (err) { /* non-JSON response */ }
  if (!res.ok) {
    const message = (data && data.message) || "Request failed (status " + res.status + ")";
    throw new ApiError(message, res.status, data);
  }
  return data;
}

const api = {
  get: (path) => apiRequest(path, "GET"),
  post: (path, body) => apiRequest(path, "POST", body),
  put: (path, body) => apiRequest(path, "PUT", body),
  del: (path) => apiRequest(path, "DELETE")
};

/* Trim strings; convert numeric fields to numbers; omit blank numeric fields. */
function buildPayload(values, numberFields = []) {
  const out = {};
  for (const [key, raw] of Object.entries(values)) {
    const value = typeof raw === "string" ? raw.trim() : raw;
    if (numberFields.includes(key)) {
      if (value === "" || value === null || value === undefined) continue;
      const num = Number(value);
      if (Number.isNaN(num)) throw new Error(key.replace(/_/g, " ") + " must be a number");
      out[key] = num;
    } else {
      out[key] = value;
    }
  }
  return out;
}

function esc(text) {
  return String(text ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

/* Toast notifications */
function toast(message, type = "success") {
  let box = document.getElementById("toasts");
  if (!box) {
    box = document.createElement("div");
    box.id = "toasts";
    box.className = "toasts";
    box.setAttribute("role", "status");
    document.body.appendChild(box);
  }
  const el = document.createElement("div");
  el.className = "toast toast-" + type;
  el.textContent = message;
  box.appendChild(el);
  setTimeout(() => el.remove(), 4500);
}

/* Confirmation dialog – returns a Promise<boolean> (used for deletes in later phases) */
function confirmDialog(title, message, confirmLabel = "Delete") {
  return new Promise((resolve) => {
    const back = document.createElement("div");
    back.className = "modal-back";
    back.innerHTML =
      '<div class="modal" role="dialog" aria-modal="true"><h3>' + esc(title) + "</h3><p>" +
      esc(message) + '</p><div class="actions"><button class="btn btn-secondary" data-r="0">Cancel</button>' +
      '<button class="btn btn-danger" data-r="1">' + esc(confirmLabel) + "</button></div></div>";
    back.addEventListener("click", (e) => {
      const r = e.target.getAttribute && e.target.getAttribute("data-r");
      if (r !== null || e.target === back) { back.remove(); resolve(r === "1"); }
    });
    document.body.appendChild(back);
    back.querySelector('[data-r="0"]').focus();
  });
}

function setLoading(button, isLoading, loadingText) {
  if (isLoading) {
    button.dataset.label = button.textContent;
    button.classList.add("loading");
    button.disabled = true;
    if (loadingText) button.textContent = loadingText;
  } else {
    button.classList.remove("loading");
    button.disabled = false;
    if (button.dataset.label) button.textContent = button.dataset.label;
  }
}

function showFieldError(inputId, message) {
  const input = document.getElementById(inputId);
  const err = document.getElementById(inputId + "Error");
  if (input) input.classList.toggle("invalid", !!message);
  if (err) err.textContent = message || "";
}

function showAlert(id, message, type = "error") {
  const el = document.getElementById(id);
  if (!el) return;
  el.className = "alert alert-" + type + (message ? "" : " hidden");
  el.textContent = message || "";
}

/* Auth guard for protected pages: returns the user, or redirects to login on 401. */
async function requireAuth() {
  try {
    return await api.get("/api/auth/me");
  } catch (err) {
    if (err.status === 401) {
      window.location.replace("index.html");
      return null;
    }
    throw err;
  }
}

async function logout() {
  try { await api.post("/api/auth/logout"); } catch (err) { /* leave anyway */ }
  window.location.replace("index.html");
}

/* Sidebar + topbar shared by all faculty pages */
const ICONS = {
  dashboard: '<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/>',
  profile: '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
  publications: '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
  projects: '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>',
  education: '<path d="M22 10 12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 2 9 2 12 0v-5"/>',
  teaching: '<rect x="3" y="3" width="18" height="12" rx="1"/><path d="M8 21l4-6 4 6"/>',
  achievements: '<circle cx="12" cy="8" r="6"/><path d="M15.5 13.5 17 22l-5-3-5 3 1.5-8.5"/>',
  directory: '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/><path d="M8 11h6M11 8v6"/>',
  departments: '<path d="M3 21h18M5 21V7l7-4 7 4v14M9 10h.01M15 10h.01M9 14h.01M15 14h.01M10 21v-3h4v3"/>',
  research: '<path d="M6 3h12v18l-6-4-6 4z"/><path d="M9 8h6M9 12h6"/>',
  logout: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/>',
  menu: '<line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/>'
};

function icon(name) {
  return '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">' + ICONS[name] + "</svg>";
}

const NAV = [
  { key: "dashboard", label: "Dashboard", href: "dashboard.html" },
  { key: "directory", label: "Faculty directory", href: "directory.html" },
  { key: "departments", label: "Departments", href: "departments.html" },
  { key: "research", label: "Research & publications", href: "research.html" },
  { key: "profile", label: "My profile", href: "profile.html" },
  { key: "publications", label: "Publications", href: "publications.html" },
  { key: "projects", label: "Projects", href: "projects.html" },
  { key: "education", label: "Education", href: "education.html" },
  { key: "teaching", label: "Teaching experience", href: "teaching.html" },
  { key: "achievements", label: "Achievements", href: "achievements.html" }
];

function initShell(user, activeKey, pageTitle) {
  const sidebar = document.getElementById("sidebar");
  sidebar.innerHTML =
    '<div class="sb-brand"><span class="brand-mark">' + icon("education") + "</span>FacultyHub</div>" +
    '<nav class="sb-nav" aria-label="Main">' +
    NAV.map((n) => '<a class="sb-link" href="' + n.href + '"' +
      (n.key === activeKey ? ' aria-current="page"' : "") + ">" + icon(n.key) + n.label + "</a>").join("") +
    '</nav><div class="sb-foot">Smart Faculty Profile Maintenance</div>';

  const scrim = document.getElementById("scrim");
  const toggle = (open) => { sidebar.classList.toggle("open", open); scrim.classList.toggle("hidden", !open); };
  document.getElementById("menuBtn").addEventListener("click", () => toggle(true));
  scrim.addEventListener("click", () => toggle(false));

  document.getElementById("pageTitle").textContent = pageTitle || "";
  document.getElementById("userName").textContent = user.username;
  document.getElementById("userRole").textContent = user.role;
  document.getElementById("userAvatar").textContent = (user.username || "?").charAt(0);
  document.getElementById("logoutBtn").addEventListener("click", logout);
}
