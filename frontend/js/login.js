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
