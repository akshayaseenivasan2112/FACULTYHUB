(async function () {
  const status = document.getElementById("researchStatus");
  const list = document.getElementById("publicationList");
  try {
    const user = await requireAuth();
    if (!user) return;
    initShell(user, "research", "Research & publications");
    const publications = await api.get("/api/directory/publications");
    if (!publications.length) {
      list.innerHTML = '<div class="empty card"><strong>No publications found</strong>Publications added to faculty profiles will appear here.</div>';
      return;
    }
    list.innerHTML = publications.map((item) =>
      '<article class="publication-card card"><div class="publication-year">' + esc(item.publication_year || "—") + '</div><div class="publication-copy"><p class="eyebrow">' + esc(item.publication_type || "PUBLICATION") + '</p><h2>' + esc(item.title) + '</h2>' +
      '<p class="publication-meta">' + esc(item.journal || "Journal not specified") + '</p><p class="research-areas"><strong>Research areas</strong> ' + esc(item.research_interests || "Not specified") + '</p><a href="faculty-detail.html?internal=1&id=' + encodeURIComponent(item.faculty_id) + '">' + esc(item.author) + " <span aria-hidden=\"true\">→</span></a></div></article>"
    ).join("");
  } catch (error) {
    status.innerHTML = '<div class="alert alert-error">' + esc(error.message) + "</div>";
  }
})();
