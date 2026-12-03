(async function () {
  const status = document.getElementById("profileStatus");
  const container = document.getElementById("facultyProfile");
  try {
    const params = new URLSearchParams(window.location.search);
    const id = params.get("id");
    if (!id || !/^\d+$/.test(id)) throw new Error("A valid faculty profile was not specified.");
    const endpoint = params.has("internal") ? "/api/directory/faculty/" : "/api/directory/public/faculty/";
    const profile = await api.get(endpoint + encodeURIComponent(id));
    status.innerHTML = "";
    renderProfile(profile);
  } catch (error) {
    status.innerHTML = '<div class="alert alert-error">' + esc(error.message) + "</div>";
  }

  document.getElementById("printProfile").addEventListener("click", () => window.print());

  function list(items, emptyText) {
    return items && items.length
      ? "<ul>" + items.map((item) => "<li>" + esc(item) + "</li>").join("") + "</ul>"
      : '<p class="muted-copy">' + esc(emptyText) + "</p>";
  }

  function renderProfile(p) {
    const photo = /^https:\/\//i.test(p.photo_url || "") ? '<img class="profile-avatar" src="' + esc(p.photo_url) + '" alt="">' : "";
    const avatar = photo || '<div class="profile-avatar">' + esc(p.full_name.split(/\s+/).map((part) => part[0]).slice(-2).join("").toUpperCase()) + "</div>";
    const publications = p.publications.map((item) =>
      '<article class="profile-publication"><h3>' + esc(item.title) + '</h3><p>' + esc(item.journal || item.publication_type || "Publication") + (item.publication_year ? " · " + esc(item.publication_year) : "") + "</p></article>"
    ).join("");
    const education = p.education.map((item) =>
      '<div class="timeline-item"><strong>' + esc(item.degree) + (item.specialization ? " · " + esc(item.specialization) : "") + '</strong><span>' + esc(item.institution || "") + (item.graduation_year ? " · " + esc(item.graduation_year) : "") + "</span></div>"
    ).join("");
    const experience = p.teaching_experience.map((item) =>
      '<div class="timeline-item"><strong>' + esc(item.designation || "Teaching experience") + " · " + esc(item.institution) + '</strong><span>' + esc(item.subject || "") + " · " + esc(item.years_of_experience || 0) + " years</span></div>"
    ).join("");
    document.getElementById("printProfile").hidden = false;
    container.innerHTML =
      '<section class="profile-hero card">' + avatar + '<div><p class="faculty-id">' + esc(p.faculty_id) + (p.is_demo ? ' <span class="demo-badge">Demo profile</span>' : "") + "</p>" +
      '<h1>' + esc(p.full_name) + '</h1><p class="faculty-title">' + esc(p.designation || "Faculty member") + " · " + esc(p.department || "Department not listed") + "</p>" +
      (/^https:\/\//i.test(p.source_url || "") ? '<p><a href="' + esc(p.source_url) + '">Official SNU Chennai profile</a></p>' : "") + '<p class="profile-statline">' + esc(p.years_of_experience) + " years teaching experience</p></div></section>" +
      '<div class="profile-sections">' +
      '<section class="card"><h2>Academic profile</h2><dl class="profile-facts"><div><dt>Qualifications</dt><dd>' + esc(p.qualifications || "Not provided") + '</dd></div><div><dt>Specialization</dt><dd>' + esc(p.specialization || "Not provided") + '</dd></div><div><dt>Subjects handled</dt><dd>' + esc(p.subjects_handled || "Not provided") + '</dd></div></dl></section>' +
      '<section class="card"><h2>Research interests</h2>' + list((p.research_interests || "").split(";").map((x) => x.trim()).filter(Boolean), "Research interests have not been added.") + '</section>' +
      '<section class="card"><h2>Skills & certifications</h2><h3 class="subheading">Skills</h3>' + list((p.skills || "").split(",").map((x) => x.trim()).filter(Boolean), "No skills listed.") + '<h3 class="subheading">Certifications</h3>' + list((p.certifications || "").split(";").map((x) => x.trim()).filter(Boolean), "No certifications listed.") + '</section>' +
      '<section class="card"><h2>Education</h2>' + (education || '<p class="muted-copy">Education details have not been added.</p>') + '</section>' +
      '<section class="card"><h2>Teaching experience</h2>' + (experience || '<p class="muted-copy">Teaching experience has not been added.</p>') + '</section>' +
      '<section class="card"><h2>Previous institutions</h2>' + list(p.previous_institutions, "No previous institutions listed.") + '</section>' +
      '<section class="card"><h2>Publications</h2>' + (publications || '<p class="muted-copy">No publications listed.</p>') + '</section>' +
      '<section class="card"><h2>Projects</h2>' + list(p.projects.map((item) => item.title), "No projects listed.") + '</section>' +
      '<section class="card"><h2>Awards and achievements</h2>' + list(p.achievements.map((item) => item.title), "No awards listed.") + '</section>' +
      '<section class="card"><h2>Professional activities</h2>' + list((p.professional_activities || "").split(/\r?\n/).filter(Boolean), "No activities listed.") + '</section>' +
      '<section class="card"><h2>Professional memberships</h2>' + list((p.memberships || "").split(";").map((x) => x.trim()).filter(Boolean), "No memberships listed.") + "</section></div>";
  }
})();
