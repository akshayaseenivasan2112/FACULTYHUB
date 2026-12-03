async function loadDashboard() {
  try {
    const user = await requireAdminUser();
    if (!user) return;
    if (user.role !== "admin") {
      document.getElementById("usersLink").style.display = "none";
      document.getElementById("manageDepartmentsLink").style.display = "none";
    }
    const stats = await api("/api/directory/dashboard");
    document.getElementById("total").textContent = stats.total_faculty;
    document.getElementById("departmentsCount").textContent = stats.department_count;
    document.getElementById("professors").textContent = stats.professor_count;
    document.getElementById("assistantProfessors").textContent = stats.assistant_professor_count;
    document.getElementById("pending").textContent = stats.pending_approvals;
    const max = Math.max(1, ...stats.department_distribution.map((item) => item.count));
    const box = document.getElementById("departments");
    box.innerHTML = "";
    if (!stats.department_distribution.length) {
      box.textContent = "No department data available.";
    }
    stats.department_distribution.forEach((item) => {
      const row = document.createElement("div");
      row.className = "bar-row";
      row.innerHTML = '<div class="bar-label"></div><div class="bar-track"><div class="bar-fill"></div></div>';
      row.querySelector(".bar-label").textContent = item.department;
      const fill = row.querySelector(".bar-fill");
      fill.style.width = (item.count / max * 100) + "%";
      fill.textContent = item.count;
      box.appendChild(row);
    });
    const activity = document.getElementById("activity");
    activity.innerHTML = "";
    if (!stats.recent_activity.length) {
      activity.textContent = "No recent faculty activity.";
    }
    stats.recent_activity.forEach((item) => {
      const row = document.createElement("p");
      row.className = "activity-row";
      const link = document.createElement("a");
      link.href = "../faculty-detail.html?internal=1&id=" + encodeURIComponent(item.id);
      link.textContent = item.full_name;
      const detail = document.createElement("span");
      detail.textContent = item.activity + " · " + (item.department || "Department not set");
      row.appendChild(link);
      row.appendChild(detail);
      activity.appendChild(row);
    });
    const recentProfiles = document.getElementById("recentProfiles");
    recentProfiles.innerHTML = "";
    if (!stats.recent_profiles.length) {
      recentProfiles.textContent = "No faculty profiles available.";
    }
    stats.recent_profiles.forEach((item) => {
      const row = document.createElement("p");
      row.className = "activity-row";
      const link = document.createElement("a");
      link.href = "../faculty-detail.html?internal=1&id=" + encodeURIComponent(item.id);
      link.textContent = item.full_name;
      const detail = document.createElement("span");
      const timestamp = item.updated_at || item.created_at;
      const date = timestamp ? new Date(timestamp).toLocaleDateString() : "Date unavailable";
      detail.textContent = (item.department || "Department not set") + " · " + date;
      row.appendChild(link);
      row.appendChild(detail);
      recentProfiles.appendChild(row);
    });
  } catch (e) {
    showMessage(e.message, true);
  }
}

loadDashboard();