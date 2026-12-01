(async function () {
  const SECTIONS = [
    { key: "publications", url: "/api/publications/" },
    { key: "projects", url: "/api/projects/" },
    { key: "education", url: "/api/education/" },
    { key: "teaching", url: "/api/teaching/" },
    { key: "achievements", url: "/api/achievements/" }
  ];
  const PROFILE_FIELDS = [
    ["qualifications", "Qualifications"],
    ["research_interests", "Research interests"],
    ["subjects_handled", "Subjects handled"]
  ];

  let user;
  try {
    user = await requireAuth();
  } catch (err) {
    document.getElementById("profileBody").innerHTML = '<div class="alert alert-error">' + esc(err.message) + "</div>";
    return;
  }
  if (!user) return;
  if (user.role !== "faculty") { window.location.replace("admin/dashboard.html"); return; }

  initShell(user, "dashboard", "Dashboard");
  document.getElementById("welcome").textContent = "Welcome back, " + user.username;

  function renderProfile(p) {
    const body = document.getElementById("profileBody");
    const sub = [p.designation, p.department].filter(Boolean).join(", ");
    body.innerHTML =
      '<h4 class="profile-name serif">' + esc(p.full_name) + "</h4>" +
      '<p class="profile-sub">' + (sub ? esc(sub) : "Designation and department not added") + "</p>" +
      '<dl class="detail-list">' +
      PROFILE_FIELDS.map(([k, label]) =>
        "<div><dt>" + label + "</dt><dd" + (p[k] ? "" : ' class="none"') + ">" +
        (p[k] ? esc(p[k]) : "Not added") + "</dd></div>").join("") + "</dl>";
  }

  function renderNoProfile() {
    document.getElementById("noProfileAlert").classList.remove("hidden");
    document.getElementById("profileBody").innerHTML =
      '<div class="empty"><strong>No profile yet</strong>Create your profile to start adding publications, projects and more.' +
      '<br><a class="btn btn-primary" href="profile.html">Create profile</a></div>';
    document.getElementById("editProfileBtn").classList.add("hidden");
  }

  let hasProfile = false;
  try {
    renderProfile(await api.get("/api/faculty/profile"));
    hasProfile = true;
  } catch (err) {
    if (err.status === 401) { window.location.replace("index.html"); return; }
    if (err.status === 404) renderNoProfile();
    else {
      document.getElementById("profileBody").innerHTML = '<div class="alert alert-error">' + esc(err.message) + "</div>";
      toast(err.message, "error");
    }
  }

  // Section endpoints return 404 until a profile exists, so only call them when it does.
  if (!hasProfile) return;
  const results = await Promise.allSettled(SECTIONS.map((s) => api.get(s.url)));
  results.forEach((r, i) => {
    const el = document.getElementById("count-" + SECTIONS[i].key);
    if (r.status === "fulfilled" && Array.isArray(r.value)) el.textContent = r.value.length;
    else {
      el.textContent = "–";
      if (r.reason && r.reason.status === 401) window.location.replace("index.html");
    }
  });
})();
