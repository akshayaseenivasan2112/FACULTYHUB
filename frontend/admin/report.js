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

let activeProfile = null;
let latestLoad = 0;

function renderReport(p) {
  activeProfile = p;
  document.getElementById("reviewActions").hidden = false;
  document.getElementById("reviewStatus").textContent = p.review_status;
  document.getElementById("publishBtn").textContent = p.is_verified ? "Record review" : "Verify and publish";
  document.getElementById("pendingBtn").hidden = !p.is_verified && !p.is_source_listed;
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
  const load = ++latestLoad;
  document.getElementById("reviewActions").hidden = true;
  document.getElementById("report").replaceChildren();
  activeProfile = null;
  try {
    const profile = await api("/api/admin/faculty/" + id);
    if (load === latestLoad) renderReport(profile);
  } catch (e) {
    if (load === latestLoad) showMessage(e.message, true);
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

async function saveReview(verified) {
  if (!activeProfile) return;
  const id = activeProfile.id;
  const selector = document.getElementById("facultySelect");
  const buttons = document.querySelectorAll("#reviewActions button");
  selector.disabled = true;
  buttons.forEach((button) => { button.disabled = true; });
  try {
    const result = await api("/api/admin/faculty/" + id + "/verify", {
      method: "PUT",
      body: JSON.stringify({ is_verified: verified })
    });
    renderReport({ ...activeProfile, ...result.profile });
    showMessage(verified ? "Review recorded. Profile is public." : "Profile returned to the review queue.", false);
  } catch (error) {
    showMessage(error.message, true);
  } finally {
    selector.disabled = false;
    buttons.forEach((button) => { button.disabled = false; });
  }
}

document.getElementById("publishBtn").addEventListener("click", () => saveReview(true));
document.getElementById("pendingBtn").addEventListener("click", () => saveReview(false));
document.getElementById("printBtn").addEventListener("click", () => window.print());
start();