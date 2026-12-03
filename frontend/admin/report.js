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
    ["Professional activities", p.professional_activities],
    ["Status", p.review_status]
  ].forEach(pair => {
    const line = document.createElement("p");
    const label = document.createElement("strong");
    label.textContent = pair[0] + ": ";
    line.appendChild(label);
    line.appendChild(document.createTextNode(pair[1] || "-"));
    top.appendChild(line);
  });
  if (/^https:\/\//i.test(p.source_url || "")) {
    const source = document.createElement("a");
    source.href = p.source_url;
    source.textContent = "Official SNU Chennai profile";
    top.appendChild(source);
  }
  box.appendChild(top);

  addSection(box, "Education", p.education);
  addSection(box, "Teaching experience", p.teaching_experience);
  addSection(box, "Publications", p.publications);
  addSection(box, "Projects", p.projects);
  addSection(box, "Achievements", p.achievements);
}

async function loadProfile(id) {
  try {
    const profile = await api("/api/admin/faculty/" + id);
    renderReport(profile);
  } catch (e) {
    showMessage(e.message, true);
  }
}

async function start() {
  try {
    const user = await requireAdminUser();
    if (!user) return;
    if (user.role !== "admin") {
      document.getElementById("usersLink").style.display = "none";
      document.getElementById("manageDepartmentsLink").style.display = "none";
    }
    const list = await api("/api/admin/faculty");
    const select = document.getElementById("facultySelect");
    list.forEach(f => {
      const option = document.createElement("option");
      option.value = f.id;
      option.textContent = f.full_name + " (" + (f.department || "Unknown") + ")";
      select.appendChild(option);
    });
    select.addEventListener("change", () => loadProfile(select.value));
    const requested = new URLSearchParams(window.location.search).get("id");
    if (list.some((item) => String(item.id) === requested)) select.value = requested;
    if (list.length > 0) loadProfile(select.value);
  } catch (e) {
    showMessage(e.message, true);
  }
}

document.getElementById("printBtn").addEventListener("click", () => window.print());
start();