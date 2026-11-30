// Set to false once Akshaya's backend is serving /app/ and you are logged in
const USE_MOCK = true;

const MOCK_FACULTY = [
  { id: 1, full_name: "Dr. A", department: "CSE", is_verified: true },
  { id: 2, full_name: "Dr. B", department: "CSE", is_verified: false },
  { id: 3, full_name: "Dr. C", department: "ECE", is_verified: true },
  { id: 4, full_name: "Dr. D", department: "Mechanical", is_verified: false }
];

async function loadDashboard() {
  try {
    let list;
    if (USE_MOCK) {
      list = MOCK_FACULTY;
    } else {
      const user = await requireAdminUser();
      if (!user) return;
      if (user.role !== "admin") {
        document.getElementById("usersLink").style.display = "none";
      }
      list = await api("/api/admin/faculty");
    }

    const verified = list.filter(f => f.is_verified).length;
    document.getElementById("total").textContent = list.length;
    document.getElementById("verified").textContent = verified;
    document.getElementById("unverified").textContent = list.length - verified;

    const counts = {};
    list.forEach(f => {
      const d = f.department || "Unknown";
      counts[d] = (counts[d] || 0) + 1;
    });
    const max = Math.max(1, ...Object.values(counts));
    const box = document.getElementById("departments");
    box.innerHTML = "";
    Object.keys(counts).sort().forEach(d => {
      const row = document.createElement("div");
      row.className = "bar-row";
      row.innerHTML = '<div class="bar-label"></div><div class="bar-track"><div class="bar-fill"></div></div>';
      row.querySelector(".bar-label").textContent = d;
      const fill = row.querySelector(".bar-fill");
      fill.style.width = (counts[d] / max * 100) + "%";
      fill.textContent = counts[d];
      box.appendChild(row);
    });
  } catch (e) {
    showMessage(e.message, true);
  }
}

loadDashboard();