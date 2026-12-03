"""Start the local FacultyHub demonstration with its own database."""
import json
import os
from pathlib import Path


def main():
    os.environ["FACULTYHUB_LOCAL_DEMO"] = "1"

    from backend.app import app, initialize_database
    from backend.auth import DEMO_ACCOUNTS
    from backend.extensions import db
    from backend.faculty import ensure_department
    from backend.import_snu import import_profiles
    from backend.models import FacultyProfile, User

    with app.app_context():
        initialize_database()
        import_profiles()
        data_file = Path(__file__).with_name("data") / "snu_faculty.json"
        sources = [
            record["source"]
            for record in json.loads(data_file.read_text(encoding="utf-8"))
        ]
        FacultyProfile.query.filter(
            FacultyProfile.source_url.in_(sources),
            FacultyProfile.reviewed_at.is_(None),
            FacultyProfile.is_verified.is_(False),
            FacultyProfile.is_source_listed.is_(False),
        ).update({"is_source_listed": True}, synchronize_session=False)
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
