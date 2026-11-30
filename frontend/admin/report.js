// Set to false once Akshaya's backend is serving /app/ and you are logged in
const USE_MOCK = true;

const MOCK_LIST = [
  { id: 1, full_name: "Dr. A", department: "CSE" },
  { id: 2, full_name: "Dr. B", department: "CSE" }
];

const MOCK_PROFILES = {
  1: {
    id: 1, user_id: 11, full_name: "Dr. A", designation: "Professor", department: "CSE",
    qualifications: "Ph.D. Computer Science", research_interests: "Machine Learning, IoT",
    subjects_handled: "Data Structures, AI", is_verified: true,
    publications: [{ title: "Smart Campus using IoT", journal: "IJCA", year: 2023 }],
    projects: [{ title: "Attendance System", year: 2022 }],
    education: [{ degree: "Ph.D.", institution: "Anna University", year: 2015 }],
    teaching_experience: [{ institution: "ABC College", role: "Professor", years: "2015-2024" }],
    achievements: [{ title: "Best Teacher Award", year: 2021 }]
  },
  2: {
    id: 2, user_id: 12, full_name: "Dr. B", designation: "Assistant Professor", department: "CSE",
    qualifications: "M.E. Computer Science", research_interests: "Networks",
    subjects_handled: "Computer Networks", is_verified: false,
    publications: [], projects: [], education: [], teaching_experience: [], achievements: []
  }
};

// Turn one item (an object) into a line of text, skipping id fields
function itemText(item) {
  if (typeof item === "string") return item;
  return Object.keys(item)
    .filter(k => k !== "id" && k !== "faculty_id")
    .map(k => item[k])
    .filter(v => v !== null && v !== "")
    .join(" - ");
}

function addSection(parent, title, items) {
  const section = document.createElement("div");
  section.className = "panel report-section";
  const h2 = document.createElement("h2");
  h2.textContent = title;
  section.appendChild(h2);
  if (!items || items.length === 0) {
    const p = document.createElement("p");
    p.textContent = "None listed.";
    section.appendChild(p);
  } else {
    const ul = document.createElement("ul");
    items.forEach(item => {
      const li = document.createElement("li");
      li.textContent = itemText(item);
      ul.appendChild(li);
    });
    section.appendChild(ul);
  }
  parent.appendChild(section);
}

function renderReport(p) {
  const box = document.getElementById("report");
  box.innerHTML = "";

  const top = document.createElement("div");
  top.className = "panel report-section report-meta";
  const name = document.createElement("h1");
  name.textContent = p.full_name || "";
  top.appendChild(name);
  [
    ["Designation", p.designation],
    ["Department", p.department],
    ["Qualifications", p.qualifications],
    ["Research interests", p.research_interests],
    ["Subjects handled", p.subjects_handled],
    ["Status", p.is_verified ? "Verified" : "Unverified"]
  ].forEach(pair => {
    const line = document.createElement("p");
    const label = document.createElement("strong");
    label.textContent = pair[0] + ": ";
    line.appendChild(label);
    line.appendChild(document.createTextNode(pair[1] || "-"));
    top.appendChild(line);
  });
  box.appendChild(top);

  addSection(box, "Education", p.education);
  addSection(box, "Teaching experience", p.teaching_experience);
  addSection(box, "Publications", p.publications);
  addSection(box, "Projects", p.projects);
  addSection(box, "Achievements", p.achievements);
}

async function loadProfile(id) {
  try {
    let profile;
    if (USE_MOCK) {
      profile = MOCK_PROFILES[id];
    } else {
      profile = await api("/api/admin/faculty/" + id);
    }
    renderReport(profile);
  } catch (e) {
    showMessage(e.message, true);
  }
}

async function start() {
  try {
    let list;
    if (USE_MOCK) {
      list = MOCK_LIST;
    } else {
      const user = await requireAdminUser();
      if (!user) return;
      if (user.role !== "admin") {
        document.getElementById("usersLink").style.display = "none";
      }
      list = await api("/api/admin/faculty");
    }
    const select = document.getElementById("facultySelect");
    list.forEach(f => {
      const option = document.createElement("option");
      option.value = f.id;
      option.textContent = f.full_name + " (" + (f.department || "Unknown") + ")";
      select.appendChild(option);
    });
    select.addEventListener("change", () => loadProfile(select.value));
    if (list.length > 0) loadProfile(list[0].id);
  } catch (e) {
    showMessage(e.message, true);
  }
}

document.getElementById("printBtn").addEventListener("click", () => window.print());
start();