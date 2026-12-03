async function checkAccess() {
  const user = await requireAdminUser();
  if (!user) return;
  // This page is for admins only. HODs go back to the dashboard.
  if (user.role !== "admin") {
    window.location.href = "dashboard.html";
  }
}

async function createUser() {
  const username = document.getElementById("username").value.trim();
  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;
  const role = document.getElementById("role").value;
  const department = document.getElementById("department").value.trim();

  if (!username || !email || !password || (role === "hod" && !department)) {
    showMessage("Please fill in all fields.", true);
    return;
  }

  try {
    await api("/api/admin/users", {
      method: "POST",
      body: JSON.stringify({ username: username, email: email, password: password, role: role, department: department })
    });
    showMessage("Account created for " + username + " (" + role + ").", false);
    document.getElementById("username").value = "";
    document.getElementById("email").value = "";
    document.getElementById("password").value = "";
    document.getElementById("department").value = "";
  } catch (e) {
    showMessage(e.message, true);
  }
}

document.getElementById("createBtn").addEventListener("click", createUser);
checkAccess();