(async function () {
  const FIELDS = [
    "full_name", "designation", "department", "photo_url", "specialization",
    "qualifications", "research_interests", "subjects_handled", "skills",
    "certifications", "memberships", "professional_activities"
  ];
  const form = document.getElementById("profileForm");
  const saveBtn = document.getElementById("saveBtn");
  let exists = false; // false = create (POST), true = edit (PUT)

  let user;
  try {
    user = await requireAuth();
  } catch (err) {
    document.getElementById("loading").innerHTML = '<div class="alert alert-error">' + esc(err.message) + "</div>";
    return;
  }
  if (!user) return;
  if (user.role !== "faculty") { window.location.replace("admin/dashboard.html"); return; }
  initShell(user, "profile", "My profile");

  function fillForm(p) {
    document.getElementById("publicationStatus").textContent = p.is_verified
      ? "Published" : "Verification pending. Your profile will appear in the directory after approval.";
    FIELDS.forEach((f) => { document.getElementById(f).value = p[f] || ""; });
  }

  function setMode(isEdit) {
    exists = isEdit;
    document.getElementById("heading").textContent = isEdit ? "My profile" : "Create your profile";
    document.getElementById("subheading").textContent = isEdit
      ? "Update your details and save the changes."
      : "Add your details to start building your faculty record. Only full name is required.";
    saveBtn.textContent = isEdit ? "Save changes" : "Create profile";
    saveBtn.dataset.label = saveBtn.textContent;
  }

  try {
    fillForm(await api.get("/api/faculty/profile"));
    setMode(true);
  } catch (err) {
    if (err.status === 401) { window.location.replace("index.html"); return; }
    if (err.status === 404) setMode(false);
    else {
      document.getElementById("loading").innerHTML = '<div class="alert alert-error">' + esc(err.message) + "</div>";
      return;
    }
  }
  document.getElementById("loading").classList.add("hidden");
  document.getElementById("formCard").classList.remove("hidden");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const values = {};
    FIELDS.forEach((f) => { values[f] = document.getElementById(f).value; });
    const payload = buildPayload(values);

    showFieldError("full_name", payload.full_name ? "" : "Enter your full name.");
    if (!payload.full_name) return;

    showAlert("formAlert", "");
    setLoading(saveBtn, true, exists ? "Saving…" : "Creating…");
    try {
      const data = exists
        ? await api.put("/api/faculty/profile", payload)
        : await api.post("/api/faculty/profile", payload);
      setLoading(saveBtn, false);
      if (data && data.profile) fillForm(data.profile);
      const wasCreate = !exists;
      setMode(true);
      toast(wasCreate ? "Profile created." : "Profile updated.");
    } catch (err) {
      setLoading(saveBtn, false);
      if (err.status === 401) { window.location.replace("index.html"); return; }
      showAlert("formAlert", err.message);
      toast(err.message, "error");
    }
  });
})();
