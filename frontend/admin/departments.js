let departments = [];
let faculty = [];
let editingId = null;

async function loadDepartments() {
  try {
    const user = await requireAdminUser();
    if (!user) return;
    if (user.role !== "admin") {
      window.location.replace("dashboard.html");
      return;
    }
    [departments, faculty] = await Promise.all([
      api("/api/admin/departments"),
      api("/api/directory/faculty")
    ]);
    fillFacultySelect();
    renderDepartments();
  } catch (error) {
    showMessage(error.message, true);
  }
}

function fillFacultySelect() {
  updateFacultyChoices();
}

function updateFacultyChoices() {
  const select = document.getElementById("departmentHead");
  const selected = select.value;
  const departmentName = document.getElementById("departmentName").value.trim().toLowerCase();
  select.innerHTML = '<option value="">Not assigned</option>';
  faculty.filter((person) =>
    !departmentName || (person.department || "").toLowerCase() === departmentName
  ).forEach((person) => {
    const option = document.createElement("option");
    option.value = person.id;
    option.textContent = person.full_name + " · " + (person.department || "Department not set");
    select.appendChild(option);
  });
  if ([...select.options].some((option) => option.value === selected)) {
    select.value = selected;
  }
}

function renderDepartments() {
  const body = document.getElementById("departmentRows");
  body.innerHTML = "";
  if (!departments.length) {
    body.innerHTML = '<tr><td colspan="4">No departments yet. Add the first department above.</td></tr>';
    return;
  }
  departments.forEach((department) => {
    const row = document.createElement("tr");
    const name = document.createElement("td");
    const title = document.createElement("strong");
    title.textContent = department.name;
    name.appendChild(title);
    if (department.description) {
      const description = document.createElement("div");
      description.textContent = department.description;
      name.appendChild(description);
    }
    const count = document.createElement("td");
    count.textContent = department.faculty_count;
    const head = document.createElement("td");
    head.textContent = department.head ? department.head.full_name : "Not assigned";
    const actions = document.createElement("td");
    actions.className = "row-actions";
    const edit = document.createElement("button");
    edit.type = "button";
    edit.textContent = "Edit";
    edit.addEventListener("click", () => beginEdit(department));
    const remove = document.createElement("button");
    remove.type = "button";
    remove.textContent = "Delete";
    remove.addEventListener("click", () => deleteDepartment(department));
    actions.appendChild(edit);
    actions.appendChild(remove);
    [name, count, head, actions].forEach((cell) => row.appendChild(cell));
    body.appendChild(row);
  });
}

function beginEdit(department) {
  editingId = department.id;
  document.getElementById("departmentName").value = department.name;
  document.getElementById("departmentDescription").value = department.description || "";
  document.getElementById("departmentHead").value = department.head_faculty_id || "";
  document.getElementById("saveDepartment").textContent = "Save changes";
  document.getElementById("cancelEdit").hidden = false;
  document.getElementById("departmentName").focus();
}

function resetForm() {
  editingId = null;
  document.getElementById("departmentForm").reset();
  updateFacultyChoices();
  document.getElementById("saveDepartment").textContent = "Add department";
  document.getElementById("cancelEdit").hidden = true;
}

async function saveDepartment(event) {
  event.preventDefault();
  const payload = {
    name: document.getElementById("departmentName").value.trim(),
    description: document.getElementById("departmentDescription").value.trim(),
    head_faculty_id: document.getElementById("departmentHead").value
  };
  try {
    await api(
      editingId ? "/api/admin/departments/" + editingId : "/api/admin/departments",
      { method: editingId ? "PUT" : "POST", body: JSON.stringify(payload) }
    );
    showMessage("Department saved.", false);
    resetForm();
    departments = await api("/api/admin/departments");
    renderDepartments();
  } catch (error) {
    showMessage(error.message, true);
  }
}

async function deleteDepartment(department) {
  if (!window.confirm("Delete " + department.name + "? Departments with faculty or assigned HODs cannot be deleted.")) return;
  try {
    await api("/api/admin/departments/" + department.id, { method: "DELETE" });
    showMessage("Department deleted.", false);
    departments = await api("/api/admin/departments");
    renderDepartments();
  } catch (error) {
    showMessage(error.message, true);
  }
}

document.getElementById("departmentForm").addEventListener("submit", saveDepartment);
document.getElementById("departmentName").addEventListener("input", updateFacultyChoices);
document.getElementById("cancelEdit").addEventListener("click", resetForm);
loadDepartments();
