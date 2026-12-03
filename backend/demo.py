"""Start the local FacultyHub demonstration with its own database."""
import os


def main():
    os.environ["FACULTYHUB_LOCAL_DEMO"] = "1"

    from backend.app import app, initialize_database
    from backend.auth import DEMO_ACCOUNTS
    from backend.extensions import db
    from backend.faculty import ensure_department
    from backend.models import FacultyProfile, User

    with app.app_context():
        initialize_database()
        for role, email in DEMO_ACCOUNTS.items():
            if not User.query.filter_by(email=email).first():
                account = User(username=f"demo-{role}", email=email, password_hash="!", role=role)
                db.session.add(account)
                db.session.flush()
                if role == "faculty":
                    department = "Computer Science and Engineering"
                    ensure_department(department)
                    db.session.add(FacultyProfile(
                        user_id=account.id,
                        full_name="Demo Faculty Member",
                        designation="Assistant Professor",
                        department=department,
                        qualifications="Ph.D. in Computer Science",
                        research_interests="Machine Learning; Computer Architecture",
                        subjects_handled="Introduction to Machine Learning",
                        professional_activities="Faculty seminar coordinator",
                    ))
        db.session.commit()
    app.run(host="127.0.0.1", port=5052, debug=False)


if __name__ == "__main__":
    main()
