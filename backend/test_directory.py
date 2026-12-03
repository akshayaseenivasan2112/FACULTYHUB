import unittest

from werkzeug.security import generate_password_hash

from backend.app import app, initialize_database
from backend.extensions import db
from backend.models import Department, FacultyProfile, User
from backend.seed_demo import DEMO_PASSWORD, seed_demo_data


class DirectoryIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite://",
            SECRET_KEY="test-secret",
        )

    def setUp(self):
        with app.app_context():
            db.drop_all()
            db.create_all()
            admin = User(
                username="demo-admin",
                email="admin@example.com",
                password_hash=generate_password_hash("AdminDemo2026!"),
                role="admin",
            )
            db.session.add(admin)
            db.session.commit()
        self.client = app.test_client()

    def login(self, email, password):
        response = self.client.post(
            "/api/auth/login",
            json={"email": email, "password": password},
        )
        self.assertEqual(response.status_code, 200, response.get_json())

    def test_seed_directory_dashboard_and_existing_profile_crud(self):
        with app.app_context():
            self.assertEqual(seed_demo_data(), 18)
            self.assertEqual(seed_demo_data(), 0)
            self.assertEqual(FacultyProfile.query.count(), 18)
            self.assertTrue(all(
                item.email.endswith("@example.com")
                for item in User.query.filter(User.role == "faculty").all()
                if item.username.startswith("demo-")
            ))

        self.login("admin@example.com", "AdminDemo2026!")
        results = self.client.get("/api/directory/faculty?q=ANANYA&department=Computer%20Science%20and%20Engineering")
        self.assertEqual(results.status_code, 200)
        self.assertEqual(len(results.get_json()), 1)
        self.assertEqual(results.get_json()[0]["full_name"], "Ananya Iyer")
        self.assertGreaterEqual(results.get_json()[0]["years_of_experience"], 18)
        filtered = self.client.get(
            "/api/directory/faculty?q=roHaN&department=Computer%20Science%20and%20Engineering"
            "&designation=Associate%20Professor&min_years=10&max_years=15"
        )
        self.assertEqual([item["full_name"] for item in filtered.get_json()], ["Rohan Mehta"])
        self.assertEqual(
            self.client.get("/api/directory/faculty?q=not-a-real-name").get_json(),
            [],
        )

        profile_id = results.get_json()[0]["id"]
        details = self.client.get("/api/directory/faculty/{}".format(profile_id)).get_json()
        self.assertEqual(details["faculty_id"], "FH26-001")
        self.assertEqual(len(details["education"]), 3)
        self.assertEqual(len(details["publications"]), 1)
        self.assertTrue(details["is_demo"])
        self.assertTrue(details["skills"])
        self.assertTrue(details["certifications"])
        self.assertTrue(details["previous_institutions"])

        stats = self.client.get("/api/directory/dashboard").get_json()
        self.assertEqual(stats["total_faculty"], 18)
        self.assertEqual(stats["department_count"], 6)
        self.assertEqual(stats["professor_count"], 6)
        self.assertEqual(stats["assistant_professor_count"], 6)
        self.assertEqual(stats["pending_approvals"], 4)
        self.assertEqual(sum(row["count"] for row in stats["department_distribution"]), 18)
        self.assertEqual(len(self.client.get("/api/directory/publications").get_json()), 18)

        departments = self.client.get("/api/directory/departments").get_json()
        self.assertEqual(len(departments), 6)
        self.assertTrue(all(item["head"]["id"] for item in departments))
        new_department = self.client.post(
            "/api/admin/departments",
            json={"name": "Interdisciplinary Studies", "description": "Cross-campus collaboration"},
        )
        self.assertEqual(new_department.status_code, 201)
        self.assertIsNone(new_department.get_json()["head"])
        department_id = new_department.get_json()["id"]
        renamed = self.client.put(
            "/api/admin/departments/{}".format(department_id),
            json={"name": "Interdisciplinary Research"},
        )
        self.assertEqual(renamed.status_code, 200)
        self.assertEqual(renamed.get_json()["name"], "Interdisciplinary Research")
        removed = self.client.delete("/api/admin/departments/{}".format(department_id))
        self.assertEqual(removed.status_code, 200)

        created = self.client.post(
            "/api/auth/register",
            json={"username": "sample-faculty", "email": "sample@example.com", "password": "SamplePass1!"},
        )
        self.assertEqual(created.status_code, 201)
        self.login("sample@example.com", "SamplePass1!")
        created_profile = self.client.post(
            "/api/faculty/profile",
            json={"full_name": "Sample Faculty", "department": "Physics", "designation": "Assistant Professor"},
        )
        self.assertEqual(created_profile.status_code, 201)
        self.assertTrue(created_profile.get_json()["profile"]["faculty_id"])
        updated = self.client.put(
            "/api/faculty/profile",
            json={"specialization": "Astrophysics", "skills": "Python, data analysis"},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.get_json()["profile"]["specialization"], "Astrophysics")
        teaching = self.client.post(
            "/api/teaching/",
            json={"institution": "Sample University", "years_of_experience": 2},
        )
        self.assertEqual(teaching.status_code, 201)
        experience_id = teaching.get_json()["teaching_experience"]["id"]
        revised = self.client.put(
            "/api/teaching/{}".format(experience_id),
            json={"years_of_experience": 3},
        )
        self.assertEqual(revised.status_code, 200)
        deleted = self.client.delete("/api/teaching/{}".format(experience_id))
        self.assertEqual(deleted.status_code, 200)

    def test_hod_scope_and_assignment(self):
        self.login("admin@example.com", "AdminDemo2026!")
        created = self.client.post(
            "/api/admin/users",
            json={
                "username": "cse-hod",
                "email": "cse.hod@example.com",
                "password": "HodDemo2026!",
                "role": "hod",
                "department": "Computer Science and Engineering",
            },
        )
        self.assertEqual(created.status_code, 201)
        with app.app_context():
            seed_demo_data()
            department = Department.query.filter_by(
                name="Computer Science and Engineering"
            ).first()
            department_id = department.id
        renamed = self.client.put(
            "/api/admin/departments/{}".format(department_id),
            json={"name": "Computer Systems Engineering"},
        )
        self.assertEqual(renamed.status_code, 200)
        self.client.post("/api/auth/logout")
        self.login("cse.hod@example.com", "HodDemo2026!")
        faculty = self.client.get("/api/admin/faculty").get_json()
        self.assertEqual(len(faculty), 4)
        self.assertTrue(all(item["department"] == "Computer Systems Engineering" for item in faculty))
        department_list = self.client.get("/api/directory/departments").get_json()
        self.assertEqual([item["name"] for item in department_list], ["Computer Systems Engineering"])
        self.assertEqual(self.client.get("/api/directory/dashboard").get_json()["department_count"], 1)
        physics = self.client.get("/api/directory/faculty?q=Gautam").get_json()
        self.assertEqual(physics, [])
        out_of_scope = self.client.put("/api/admin/faculty/16/verify", json={"is_verified": True})
        self.assertEqual(out_of_scope.status_code, 404)

    def test_existing_database_gets_optional_columns_without_losing_profiles(self):
        with app.app_context():
            db.drop_all()
            db.session.execute(db.text(
                "CREATE TABLE user (id INTEGER PRIMARY KEY, username VARCHAR(100) NOT NULL, "
                "email VARCHAR(120) NOT NULL, password_hash VARCHAR(255) NOT NULL, role VARCHAR(20) NOT NULL)"
            ))
            db.session.execute(db.text(
                "CREATE TABLE faculty_profile (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL UNIQUE, "
                "full_name VARCHAR(150) NOT NULL, designation VARCHAR(100), department VARCHAR(100), "
                "qualifications TEXT, research_interests TEXT, subjects_handled TEXT, is_verified BOOLEAN)"
            ))
            db.session.execute(db.text(
                "INSERT INTO user (id, username, email, password_hash, role) "
                "VALUES (1, 'legacy', 'legacy@example.com', 'hash', 'faculty')"
            ))
            db.session.execute(db.text(
                "INSERT INTO faculty_profile (id, user_id, full_name, department, is_verified) "
                "VALUES (1, 1, 'Legacy Faculty', 'Physics', 1)"
            ))
            db.session.commit()
            initialize_database()
            profile = db.session.get(FacultyProfile, 1)
            self.assertEqual(profile.full_name, "Legacy Faculty")
            self.assertIsNone(profile.faculty_id)
            self.assertFalse(profile.is_demo)


if __name__ == "__main__":
    unittest.main()
