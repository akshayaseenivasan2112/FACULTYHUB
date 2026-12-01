(function () {
  const form = document.getElementById("registerForm");
  const btn = document.getElementById("registerBtn");
  const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

  document.querySelectorAll("[data-toggle]").forEach((b) => {
    b.addEventListener("click", () => {
      const input = document.getElementById(b.dataset.toggle);
      const show = input.type === "password";
      input.type = show ? "text" : "password";
      b.textContent = show ? "Hide" : "Show";
    });
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const username = document.getElementById("username").value.trim();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;
    const confirm = document.getElementById("confirmPassword").value;

    const errors = {
      username: username ? "" : "Enter a username.",
      email: !email ? "Enter your email address." : !EMAIL_RE.test(email) ? "Enter a valid email address." : "",
      password: !password ? "Enter a password." : password.length < 6 ? "Use at least 6 characters." : "",
      confirmPassword: !confirm ? "Confirm your password." : confirm !== password ? "Passwords do not match." : ""
    };
    Object.keys(errors).forEach((id) => showFieldError(id, errors[id]));
    if (Object.values(errors).some(Boolean)) return;

    showAlert("formAlert", "");
    setLoading(btn, true, "Creating account…");
    try {
      await api.post("/api/auth/register", { username, email, password });
      window.location.href = "index.html?registered=1";
    } catch (err) {
      showAlert("formAlert", err.message);
      setLoading(btn, false);
    }
  });
})();
