(async function () {
  const status = document.getElementById("departmentStatus");
  const grid = document.getElementById("departmentGrid");
  try {
    const user = await requireAuth();
    if (!user) return;
    initShell(user, "departments", "Departments");
    const departments = await api.get("/api/directory/departments");
    if (!departments.length) {
      grid.innerHTML = '<div class="empty card"><strong>No departments available</strong>Department information will appear as faculty profiles are added.</div>';
      return;
    }
    grid.innerHTML = departments.map((department) => {
      const head = department.head
        ? '<p class="department-head">Department head <a href="faculty-detail.html?internal=1&id=' + encodeURIComponent(department.head.id) + '">' + esc(department.head.full_name) + '</a><span>' + esc(department.head.designation || "") + "</span></p>"
        : '<p class="department-head">Department head <span>Not assigned</span></p>';
      return '<article class="department-card card"><div class="department-card-heading"><span class="department-icon" aria-hidden="true">⌂</span><span class="badge">' + esc(department.faculty_count) + (department.faculty_count === 1 ? " faculty member" : " faculty members") + "</span></div>" +
      '<h2>' + esc(department.name) + '</h2>' + head +
      (department.description ? '<p class="muted-copy">' + esc(department.description) + "</p>" : "") +
      '<div class="department-members"><strong>Faculty team</strong><ul>' + department.faculty.map((person) =>
        '<li><a href="faculty-detail.html?internal=1&id=' + encodeURIComponent(person.id) + '">' + esc(person.full_name) + '</a><span>' + esc(person.designation || "") + "</span></li>"
      ).join("") + "</ul></div></article>";
    }).join("");
  } catch (error) {
    status.innerHTML = '<div class="alert alert-error">' + esc(error.message) + "</div>";
  }
})();
