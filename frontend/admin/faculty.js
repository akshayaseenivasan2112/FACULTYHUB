let faculty = [];

async function loadFaculty() {
  try {
    const user = await requireAdminUser();
    if (!user) return;
    if (user.role !== "admin") {
      document.getElementById("usersLink").style.display = "none";
      document.getElementById("manageDepartmentsLink").style.display = "none";
    }
    faculty = await api("/api/admin/faculty");
    fillDepartmentFilter();
    if (new URLSearchParams(location.search).get("status") === "pending") {
      document.getElementById("statusFilter").value = "unverified";
    }
    render();
  } catch (error) {
    showMessage(error.message, true);
  }
}

function fillDepartmentFilter() {
  const select = document.getElementById("deptFilter");
  [...new Set(faculty.map((item) => item.department).filter(Boolean))]
    .sort((a, b) => a.localeCompare(b))
    .forEach((value) => {
      const option = document.createElement("option");
      option.value = value;
      option.textContent = value;
      select.appendChild(option);
    });
}

function render() {
  const text = document.getElementById("search").value.trim().toLowerCase();
  const department = document.getElementById("deptFilter").value;
  const status = document.getElementById("statusFilter").value;
  const shown = faculty.filter((item) => {
    if (text && !(item.full_name || "").toLowerCase().includes(text)) return false;
    if (department && item.department !== department) return false;
    if (status === "verified" && !item.is_verified) return false;
    if (status === "unverified" && item.review_status !== "Verification pending") return false;
    if (status === "review-due" && item.review_status !== "Review due") return false;
    return true;
  });
  const body = document.getElementById("rows");
  body.innerHTML = "";
  if (!shown.length) {
    body.innerHTML = '<tr><td colspan="6">No faculty found.</td></tr>';
    return;
  }
  shown.forEach((item) => {
    const row = document.createElement("tr");
    const idCell = document.createElement("td");
    idCell.textContent = item.faculty_id || "FH-" + String(item.id).padStart(4, "0");
    const nameCell = document.createElement("td");
    nameCell.textContent = item.full_name || "";
    const designationCell = document.createElement("td");
    designationCell.textContent = item.designation || "";
    const departmentCell = document.createElement("td");
    departmentCell.textContent = item.department || "";
    const statusCell = document.createElement("td");
    const badge = document.createElement("span");
    badge.className = "badge " + (item.is_verified ? "yes" : "no");
    badge.textContent = item.review_status;
    statusCell.appendChild(badge);
    const actionCell = document.createElement("td");
    const button = document.createElement("button");
    button.className = "row-btn" + (item.is_verified ? " warn" : "");
    button.textContent = item.is_verified ? "Unpublish" : "Verify and publish";
    button.addEventListener("click", () => toggleApproval(item));
    const review = document.createElement("a");
    review.href = "report.html?id=" + encodeURIComponent(item.id);
    review.textContent = "Review profile";
    actionCell.append(review, document.createTextNode(" "), button);
    if (item.is_verified) {
      const reviewed = document.createElement("button");
      reviewed.className = "row-btn";
      reviewed.textContent = "Record review";
      reviewed.addEventListener("click", () => toggleApproval(item, true));
      actionCell.append(" ", reviewed);
    }
    [idCell, nameCell, designationCell, departmentCell, statusCell, actionCell]
      .forEach((cell) => row.appendChild(cell));
    body.appendChild(row);
  });
}

async function toggleApproval(item, nextValue = !item.is_verified) {
  try {
    const result = await api("/api/admin/faculty/" + item.id + "/verify", {
      method: "PUT",
      body: JSON.stringify({ is_verified: nextValue })
    });
    Object.assign(item, result.profile);
    showMessage(item.full_name + (nextValue ? " approved." : " marked for review."), false);
    render();
  } catch (error) {
    showMessage(error.message, true);
  }
}

document.getElementById("search").addEventListener("input", render);
document.getElementById("deptFilter").addEventListener("change", render);
document.getElementById("statusFilter").addEventListener("change", render);
loadFaculty();
