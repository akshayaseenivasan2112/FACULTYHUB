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

## Public directory and verification

Open `/app/directory.html` to browse verified profiles without signing in. Search by faculty name, subject, or research topic, and combine search with department, designation, and experience filters. Exact research and teaching matches rank above publication and department matches. Faculty sign up, sign in, and save their profile in **My profile**. Administrators use **Faculty → Verification pending → Review profile** to inspect it. The **Verify and publish** action requires a name, designation, department, and qualifications. Approval is reversible through **Unpublish**. Faculty edits to the core profile return it to the verification queue.

Run `python -m backend.import_snu` once from the repository root to load the bundled snapshot of 139 linked [SNU Chennai profiles](https://www.snuchennai.edu.in/faculty/). The importer can be rerun without duplicating source URLs. Imported records begin as pending, and their placeholder accounts cannot sign in. Verify profiles against their official source before approval. Missing information and inconsistencies in source pages require manual review. For a search demo, verify the records for Sakali Raghavendra Kumar and Sree Hari Veeramachaneni, then search for Computer Architecture.

Use **Faculty → Review due** to find records last reviewed at least 180 days ago. **Record review** resets the timer. Use **Report** for a printable profile or a roster CSV scoped to the signed-in administrator or HOD. For a hosted deployment, configure a strong stable `SECRET_KEY` and persistent SQLite storage.

## Local faculty and administrator demo

Run `python -m backend.demo` and open `http://127.0.0.1:5052/app/index.html`.
This demo uses a separate `facultyhub_demo.db` and listens on your own computer. Choose **Try faculty demo** to edit the sample profile, or **Try administrator demo** to open the pending queue. Select **Review profile** to view academic details, then **Verify and publish** or **Mark for review**. Sign out between roles. Normal FacultyHub sign-in continues to require an existing email and password.
