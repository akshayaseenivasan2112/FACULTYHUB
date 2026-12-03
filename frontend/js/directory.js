(async function () {
  const search = document.getElementById("facultySearch");
  const department = document.getElementById("departmentFilter");
  const designation = document.getElementById("designationFilter");
  const years = document.getElementById("yearsFilter");
  const grid = document.getElementById("facultyGrid");
  const status = document.getElementById("directoryStatus");
  let timer;
  let newestRequest = 0;
  let hasPublishedProfiles = false;

  try {
    const allFaculty = await api.get("/api/directory/public/faculty");
    hasPublishedProfiles = allFaculty.length > 0;
    [...new Set(allFaculty.map((item) => item.department).filter(Boolean))]
      .sort((a, b) => a.localeCompare(b))
      .forEach((value) => department.add(new Option(value, value)));
    [...new Set(allFaculty.map((item) => item.designation).filter(Boolean))]
      .sort((a, b) => a.localeCompare(b))
      .forEach((value) => {
        const option = document.createElement("option");
        option.value = value;
        option.textContent = value;
        designation.appendChild(option);
      });
    await loadFaculty();
  } catch (error) {
    document.getElementById("resultCount").textContent = "Faculty directory unavailable";
    status.innerHTML = '<div class="alert alert-error">' + esc(error.message) + "</div>";
  }

  function avatarData(name) {
    let hash = 0;
    for (const char of name) hash = (hash * 31 + char.charCodeAt(0)) >>> 0;
    const colors = ["#174c58", "#315e67", "#6a5364", "#48604e", "#8a673d"];
    const initials = name.split(/\s+/).filter(Boolean).slice(-2).map((part) => part[0]).join("").toUpperCase();
    const svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160"><circle cx="80" cy="80" r="80" fill="' + colors[hash % colors.length] + '"/><text x="80" y="98" text-anchor="middle" font-family="sans-serif" font-size="52" font-weight="600" fill="#fff">' + esc(initials) + "</text></svg>";
    return "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg);
  }

  function render(items) {
    document.getElementById("resultCount").textContent =
      items.length + (items.length === 1 ? " faculty member" : " faculty members");
    status.innerHTML = "";
    if (!items.length) {
      grid.innerHTML = hasPublishedProfiles
        ? '<div class="empty card"><strong>No matching faculty</strong>Try a different topic or broaden your filters.</div>'
        : '<div class="empty card"><strong>No verified profiles yet</strong>Faculty profiles appear here after verification.</div>';
      return;
    }
    grid.innerHTML = items.map((item) => {
      const fallback = avatarData(item.full_name);
      const img = /^https:\/\//i.test(item.photo_url || "") ? esc(item.photo_url) : fallback;
      return '<article class="faculty-card">' +
        '<div class="faculty-card-photo"><img src="' + img + '" data-fallback="' + fallback + '" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.onerror=null;this.src=this.dataset.fallback"></div>' +
        '<div class="faculty-card-body"><p class="faculty-id">' + esc(item.faculty_id) + (item.is_demo ? ' <span class="demo-badge">Demo</span>' : "") + "</p>" +
        '<h2>' + esc(item.full_name) + '</h2><p class="faculty-title">' + esc(item.designation || "Faculty member") + "</p>" +
        '<p class="faculty-dept">' + esc(item.department || "Department not listed") + "</p>" +
        '<p class="faculty-experience">' + esc(item.years_of_experience) + (item.years_of_experience === 1 ? " year" : " years") + " teaching experience</p>" +
        (item.matched_field ? '<p>Match in ' + esc(item.matched_field.toLowerCase()) + '</p>' : '') +
        '<a class="btn btn-secondary btn-sm" href="faculty-detail.html?id=' + encodeURIComponent(item.id) + '">View profile <span aria-hidden="true">→</span></a></div></article>';
    }).join("");
  }

  async function loadFaculty() {
    const currentRequest = ++newestRequest;
    const params = new URLSearchParams();
    if (search.value.trim()) params.set("q", search.value.trim());
    if (department.value) params.set("department", department.value);
    if (designation.value) params.set("designation", designation.value);
    if (years.value) {
      const range = years.value.split("-");
      params.set("min_years", range[0]);
      params.set("max_years", range[1]);
    }
    const query = params.toString();
    grid.innerHTML = '<div class="loading-box"><span class="spinner"></span>Searching faculty…</div>';
    try {
      const items = await api.get("/api/directory/public/faculty" + (query ? "?" + query : ""));
      if (currentRequest === newestRequest) render(items);
    } catch (error) {
      if (currentRequest !== newestRequest) return;
      document.getElementById("resultCount").textContent = "Search could not be completed";
      status.innerHTML = '<div class="alert alert-error">' + esc(error.message) + "</div>";
      grid.innerHTML = "";
    }
  }

  function scheduleSearch() {
    clearTimeout(timer);
    timer = setTimeout(loadFaculty, 180);
  }
  search.addEventListener("input", scheduleSearch);
  department.addEventListener("change", loadFaculty);
  designation.addEventListener("change", loadFaculty);
  years.addEventListener("change", loadFaculty);
  document.getElementById("clearSearch").addEventListener("click", () => {
    search.value = "";
    search.focus();
    loadFaculty();
  });
  document.getElementById("resetFilters").addEventListener("click", () => {
    search.value = "";
    department.value = "";
    designation.value = "";
    years.value = "";
    loadFaculty();
  });
})();
