# FacultyHub

FacultyHub is a Flask and SQLite faculty profile maintenance system with role-based access for faculty, HODs, and administrators. Authenticated users can search the faculty directory, browse department teams and research publications, and view complete faculty profiles. Administrators can maintain departments, and HOD approvals are limited to their assigned department.

## Run locally

Install the requirements and start the existing Flask application:

```powershell
pip install -r requirements.txt
python -m backend.app
```

Open `http://127.0.0.1:5000/app/` to sign in or register. The database is created on application startup; newly added optional faculty and department fields are migrated without replacing existing profile data.

## Fictional demo profiles

To insert the repeat-safe set of 18 fictional faculty profiles, run:

```powershell
python -m backend.seed_demo
```

Seeded addresses use `example.com`, and each seeded faculty account uses the password printed by the command (`FacultyHubDemo2026!`). These accounts and credentials are for local demonstrations only; do not seed them into a production database. Demo profiles are marked in the data and directory.

Run the focused backend integration checks with:

```powershell
python -m unittest backend.test_directory
```
