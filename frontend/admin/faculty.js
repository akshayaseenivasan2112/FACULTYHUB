// Set to false once Akshaya's backend is serving /app/ and you are logged in
const USE_MOCK = true;

let faculty = [
  { id: 1, user_id: 11, full_name: "Dr. A", designation: "Professor", department: "CSE", is_verified: true },
  { id: 2, user_id: 12, full_name: "Dr. B", designation: "Assistant Professor", department: "CSE", is_verified: false },
  { id: 3, user_id: 13, full_name: "Dr. C", designation: "Associate Professor", department: "ECE", is_verified: true },
  { id: 4, user_id: 14, full_name: "Dr. D", designation: "Professor", department: "Mechanical", is_verified: false }
];

async function loadFaculty() {
  try {
    if (!USE_MOCK) {
      const user = await requireAdminUser();
      if (!user) return;
      if (user.role !== "admin") {
        document.getElementById("usersLink").style.display = "none";
      }
      faculty = await api("/api/admin/faculty");
    }
    fillDepartmentFilter();
    render();
  } catch (e) {
    showMessage(e.message, true);
  }
}

function fillDepartmentFilter() {
  const select = document.getElementById("deptFilter");
  const departments = [...new Set(faculty.map(f => f.department || "Unknown"))].sort();
  departments.forEach(d => {
    const option = document.createElement("option");
    option.value = d;
    option.textContent = d;
    select.appendChild(option);
  });
}

function render() {
  const text = document.getElementById("search").value.toLowerCase();
  const dept = document.getElementById("deptFilter").value;
  const status = document.getElementById("statusFilter").value;

  const shown = faculty.filter(f => {
    const name = (f.full_name || "").toLowerCase();
    const d = f.department || "Unknown";
    if (text && !name.includes(text)) return false;
    if (dept && d !== dept) return false;
    if (status === "verified" && !f.is_verified) return false;
    if (status === "unverified" && f.is_verified) return false;
    return true;
  });

  const body = document.getElementById("rows");
  body.innerHTML = "";
  if (shown.length === 0) {
    body.innerHTML = '<tr><td colspan="5">No faculty found.</td></tr>';
    return;
  }

  shown.forEach(f => {
    const tr = document.createElement("tr");
    tr.innerHTML =
      "<td></td><td></td><td></td>" +
      '<td><span class="badge"></span></td>' +
      '<td><button class="row-btn"></button></td>';
    const cells = tr.querySelectorAll("td");
    cells[0].textContent = f.full_name || "";
    cells[1].textContent = f.designation || "";
    cells[2].textContent = f.department || "";

    const badge = tr.querySelector(".badge");
    badge.textContent = f.is_verified ? "Verified" : "Unverified";
    badge.classList.add(f.is_verified ? "yes" : "no");

    const btn = tr.querySelector("button");
    btn.textContent = f.is_verified ? "Unverify" : "Verify";
    if (f.is_verified) btn.classList.add("warn");
    btn.onclick = () => toggleVerify(f);

    body.appendChild(tr);
  });
}

async function toggleVerify(f) {
  const newValue = !f.is_verified;
  try {
    if (!USE_MOCK) {
      await api("/api/admin/faculty/" + f.id + "/verify", {
        method: "PUT",
        body: JSON.stringify({ is_verified: newValue })
      });
    }
    f.is_verified = newValue;
    showMessage(f.full_name + (newValue ? " verified." : " unverified."), false);
    render();
  } catch (e) {
    showMessage(e.message, true);
  }
}

document.getElementById("search").addEventListener("input", render);
document.getElementById("deptFilter").addEventListener("change", render);
document.getElementById("statusFilter").addEventListener("change", render);

loadFaculty();