(function () {
  const form = document.getElementById("loginForm");
  const btn = document.getElementById("loginBtn");
  const pw = document.getElementById("password");
  const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

  if (new URLSearchParams(window.location.search).get("registered") === "1") {
    showAlert("formAlert", "Account created. Sign in to continue.", "success");
  }

  document.getElementById("pwToggle").addEventListener("click", (e) => {
    const show = pw.type === "password";
    pw.type = show ? "text" : "password";
    e.target.textContent = show ? "Hide" : "Show";
  });

  const demoAccess = document.getElementById("demoAccess");
  api.get("/api/auth/demo").then(({ enabled }) => {
    demoAccess.hidden = !enabled;
  }).catch(() => { demoAccess.hidden = true; });
  const demoButtons = [...demoAccess.querySelectorAll("[data-demo-role]")];
  demoButtons.forEach((button) => {
    button.addEventListener("click", async () => {
      demoButtons.forEach((item) => { item.disabled = true; });
      showAlert("formAlert", "");
      try {
        const { role } = await api.post("/api/auth/demo", { role: button.dataset.demoRole });
        window.location.href = role === "admin" ? "admin/faculty.html?status=pending" : "profile.html";
      } catch (err) {
        showAlert("formAlert", err.message);
        demoButtons.forEach((item) => { item.disabled = false; });
      }
    });
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const email = document.getElementById("email").value.trim();
    const password = pw.value;
    let ok = true;

    showFieldError("email", !email ? "Enter your email address." : !EMAIL_RE.test(email) ? "Enter a valid email address." : "");
    showFieldError("password", !password ? "Enter your password." : "");
    if (!email || !EMAIL_RE.test(email) || !password) ok = false;
    if (!ok) return;

    showAlert("formAlert", "");
    setLoading(btn, true, "Signing in…");
    try {
      const data = await api.post("/api/auth/login", { email, password });
      const role = data.user && data.user.role;
      if (role === "faculty") window.location.href = "dashboard.html";
      else if (role === "hod" || role === "admin") window.location.href = "admin/dashboard.html";
      else { showAlert("formAlert", "Your account role is not recognised."); setLoading(btn, false); }
    } catch (err) {
      showAlert("formAlert", err.message);
      setLoading(btn, false);
    }
  });
})();
