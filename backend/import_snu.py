"""Load the bundled SNU Chennai academic records into the verification queue."""
import hashlib
import json
from pathlib import Path

from backend.app import app, initialize_database
from backend.extensions import db
from backend.faculty import ensure_department
from backend.models import Achievement, FacultyProfile, Project, Publication, User


def import_profiles():
    records = json.loads((Path(__file__).parent / "data/snu_faculty.json").read_text(encoding="utf-8"))
    existing = {url for (url,) in db.session.query(FacultyProfile.source_url) if url}
    added = 0
    for record in records:
        if record["source"] in existing:
            continue
        suffix = hashlib.sha256(record["source"].encode()).hexdigest()[:24]
        user = User(username=f"snu-{suffix}", email=f"snu-{suffix}@facultyhub.invalid",
                    password_hash="!", role="faculty")
        db.session.add(user)
        db.session.flush()
        profile = FacultyProfile(
            user_id=user.id, full_name=record["name"], designation=record["designation"],
            department=record["department"], qualifications=record["qualifications"],
            research_interests=record["research"], subjects_handled=record["subjects"],
            photo_url=record["photo"], source_url=record["source"],
            professional_activities=record["activities"], is_verified=False,
        )
        ensure_department(profile.department)
        db.session.add(profile)
        db.session.flush()
        for key, model in (("publications", Publication), ("projects", Project), ("awards", Achievement)):
            for title in record[key].splitlines():
                if title.strip():
                    db.session.add(model(faculty_id=profile.id, title=title.strip()))
        existing.add(record["source"])
        added += 1
    db.session.commit()
    return added


if __name__ == "__main__":
    with app.app_context():
        initialize_database()
        print(f"Added {import_profiles()} profiles to Verification pending.")
