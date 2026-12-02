/* FacultyHub – shared list/add/edit/delete page logic for the section pages.
   Each page script calls initCrudPage(config). Needs api.js loaded first. */

function cellText(v) {
  return v === null || v === undefined || v === "" ? '<span style="color:#8A999F">–</span>' : esc(v);
}
function shorten(s, n) {
  s = String(s || "");
  return s.length > n ? s.slice(0, n).trimEnd() + "…" : s;
}
function titleCell(title, extra) {
  return "<strong>" + esc(title) + "</strong>" +
    (extra ? '<div style="color:var(--muted);font-size:.9rem">' + esc(shorten(extra, 110)) + "</div>" : "");
}

function initCrudPage(cfg) {
  (async function () {
    const root = document.getElementById("crudRoot");
    const cap = cfg.singular.charAt(0).toUpperCase() + cfg.singular.slice(1);
    const numberFields = cfg.fields.filter((f) => f.type === "number").map((f) => f.name);
    let items = [];
    let editingId = null;

    let user;
    try {
      user = await requireAuth();
    } catch (err) {
      root.innerHTML = '<div class="alert alert-error">' + esc(err.message) + "</div>";
      return;
    }
    if (!user) return;
    if (user.role !== "faculty") { window.location.replace("admin/dashboard.html"); return; }
    initShell(user, cfg.key, cfg.title);

    function fieldHtml(f) {
      const id = "f_" + f.name;
      let input;
      if (f.type === "textarea") {
        input = '<textarea class="input" id="' + id + '"></textarea>';
      } else if (f.type === "number") {
        input = '<input class="input" id="' + id + '" type="number" min="0" step="' + (f.step || 1) + '">';
      } else {
        input = '<input class="input" id="' + id + '" type="text"' + (f.suggest ? ' list="' + id + 'List"' : "") + ">" +
          (f.suggest ? '<datalist id="' + id + 'List">' + f.suggest.map((s) => '<option value="' + esc(s) + '">').join("") + "</datalist>" : "");
      }
      return '<div class="field' + (f.full ? " full" : "") + '"><label for="' + id + '">' + esc(f.label) +
        (f.required ? ' <span class="req">*</span>' : "") + "</label>" + input +
        '<p class="field-error" id="' + id + 'Error"></p></div>';
    }

    root.innerHTML =
      '<div class="page-head" style="display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap">' +
      "<div><h1>" + esc(cfg.title) + "</h1><p>" + esc(cfg.subtitle) + "</p></div>" +
      '<button class="btn btn-primary hidden" id="addBtn">Add ' + esc(cfg.singular) + "</button></div>" +
      '<section class="card hidden" id="formCard" style="max-width:760px;margin-bottom:24px">' +
      '<div class="card-head"><h3 id="formTitle"></h3></div><div id="formAlert" class="alert hidden" role="alert"></div>' +
      '<form id="recordForm" novalidate><div class="form-grid">' + cfg.fields.map(fieldHtml).join("") + "</div>" +
      '<div style="display:flex;gap:10px;flex-wrap:wrap"><button class="btn btn-primary" id="saveBtn" type="submit">Save</button>' +
      '<button class="btn btn-secondary" type="button" id="cancelBtn">Cancel</button></div></form></section>' +
      '<div id="listArea"><div class="loading-box"><span class="spinner"></span>Loading…</div></div>';

    const listArea = document.getElementById("listArea");
    const formCard = document.getElementById("formCard");
    const addBtn = document.getElementById("addBtn");
    const saveBtn = document.getElementById("saveBtn");

    function closeForm() { formCard.classList.add("hidden"); editingId = null; }

    function openForm(item) {
      editingId = item ? item.id : null;
      document.getElementById("formTitle").textContent = (item ? "Edit " : "Add ") + cfg.singular;
      saveBtn.textContent = item ? "Save changes" : "Add " + cfg.singular;
      saveBtn.dataset.label = saveBtn.textContent;
      showAlert("formAlert", "");
      cfg.fields.forEach((f) => {
        document.getElementById("f_" + f.name).value = item && item[f.name] != null ? item[f.name] : "";
        showFieldError("f_" + f.name, "");
      });
      formCard.classList.remove("hidden");
      formCard.scrollIntoView({ behavior: "smooth", block: "start" });
      document.getElementById("f_" + cfg.fields[0].name).focus();
    }

    function renderList() {
      if (!items.length) {
        listArea.innerHTML = '<div class="card empty"><strong>' + esc(cfg.emptyTitle) + "</strong>" + esc(cfg.emptyText) +
          '<br><button class="btn btn-primary" id="emptyAdd">Add ' + esc(cfg.singular) + "</button></div>";
        document.getElementById("emptyAdd").addEventListener("click", () => openForm(null));
        return;
      }
      listArea.innerHTML = '<div class="table-wrap"><table><thead><tr>' +
        cfg.columns.map((c) => "<th>" + esc(c.label) + "</th>").join("") + "<th>Actions</th></tr></thead><tbody>" +
        items.map((it) => "<tr>" + cfg.columns.map((c) => "<td>" + c.render(it) + "</td>").join("") +
          '<td><div class="row-actions"><button class="btn btn-secondary btn-sm" data-edit="' + it.id + '">Edit</button>' +
          '<button class="btn btn-danger btn-sm" data-del="' + it.id + '">Delete</button></div></td></tr>').join("") +
        "</tbody></table></div>";
    }

    async function load() {
      try {
        const data = await api.get(cfg.endpoint);
        items = Array.isArray(data) ? data : [];
        addBtn.classList.remove("hidden");
        renderList();
      } catch (err) {
        if (err.status === 401) { window.location.replace("index.html"); return; }
        addBtn.classList.add("hidden");
        if (err.status === 404) {
          listArea.innerHTML = '<div class="card empty"><strong>Create your profile first</strong>' +
            "This section unlocks once your faculty profile exists.<br>" +
            '<a class="btn btn-primary" href="profile.html">Create profile</a></div>';
        } else {
          listArea.innerHTML = '<div class="alert alert-error">' + esc(err.message) + '</div><button class="btn btn-secondary" id="retry">Try again</button>';
          document.getElementById("retry").addEventListener("click", load);
        }
      }
    }

    addBtn.addEventListener("click", () => openForm(null));
    document.getElementById("cancelBtn").addEventListener("click", closeForm);

    listArea.addEventListener("click", async (e) => {
      const btn = e.target.closest("button");
      if (!btn) return;
      const editId = btn.getAttribute("data-edit");
      const delId = btn.getAttribute("data-del");
      if (editId) {
        openForm(items.find((i) => String(i.id) === editId));
      } else if (delId) {
        const item = items.find((i) => String(i.id) === delId);
        if (!item) return;
        const ok = await confirmDialog("Delete this " + cfg.singular + "?",
          "“" + cfg.itemName(item) + "” will be removed permanently.");
        if (!ok) return;
        try {
          await api.del(cfg.endpoint + item.id);
          if (editingId === item.id) closeForm();
          toast(cap + " deleted.");
          await load();
        } catch (err) {
          if (err.status === 401) { window.location.replace("index.html"); return; }
          toast(err.message, "error");
        }
      }
    });

    document.getElementById("recordForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const values = {};
      cfg.fields.forEach((f) => { values[f.name] = document.getElementById("f_" + f.name).value; });
      let payload;
      try {
        payload = buildPayload(values, numberFields);
      } catch (err) {
        showAlert("formAlert", err.message);
        return;
      }
      let invalid = false;
      cfg.fields.filter((f) => f.required).forEach((f) => {
        const missing = !payload[f.name];
        showFieldError("f_" + f.name, missing ? "Enter " + f.label.toLowerCase() + "." : "");
        if (missing) invalid = true;
      });
      if (invalid) return;

      showAlert("formAlert", "");
      setLoading(saveBtn, true, "Saving…");
      try {
        if (editingId !== null) await api.put(cfg.endpoint + editingId, payload);
        else await api.post(cfg.endpoint, payload);
        toast(cap + (editingId !== null ? " updated." : " added."));
        setLoading(saveBtn, false);
        closeForm();
        await load();
      } catch (err) {
        setLoading(saveBtn, false);
        if (err.status === 401) { window.location.replace("index.html"); return; }
        showAlert("formAlert", err.message);
        toast(err.message, "error");
      }
    });

    await load();
  })();
}
