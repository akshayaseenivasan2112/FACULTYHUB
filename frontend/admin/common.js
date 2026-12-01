// Shared helpers for all admin pages

// Show an error message in the element with id="message"
function showMessage(text, isError) {
  const box = document.getElementById("message");
  if (!box) return;
  box.textContent = text;
  box.className = isError ? "message error" : "message success";
}

// Call the API and return the JSON. Throws an Error with the server's message if it fails.
async function api(url, options) {
  const response = await fetch(url, Object.assign({
    headers: { "Content-Type": "application/json" },
    credentials: "same-origin"
  }, options));

  let data = null;
  try {
    data = await response.json();
  } catch (e) {
    data = null;
  }

  if (!response.ok) {
    const error = new Error((data && data.message) || "Something went wrong");
    error.status = response.status;
    throw error;
  }
  return data;
}

// Check the logged-in user. Redirects if not allowed. Returns the user object.
async function requireAdminUser() {
  try {
    const user = await api("/api/auth/me");
    if (user.role === "faculty") {
      window.location.href = "../dashboard.html";
      return null;
    }
    return user;
  } catch (e) {
    window.location.href = "../index.html";
    return null;
  }
}

// Log out and go back to the login page
async function logout() {
  try {
    await api("/api/auth/logout", { method: "POST" });
  } catch (e) {
    // ignore errors, go to login anyway
  }
  window.location.href = "../index.html";
}