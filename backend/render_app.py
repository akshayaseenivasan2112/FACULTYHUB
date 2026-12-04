import json
import os
from pathlib import Path

from werkzeug.security import generate_password_hash

from backend.app import app, initialize_database
from backend.extensions import db
from backend.import_snu import import_profiles
from backend.models import FacultyProfile, User

app.config.update(SESSION_COOKIE_SECURE=True)

with app.app_context():
    initialize_database()
    import_profiles()

    snapshot = Path(__file__).with_name("data") / "snu_faculty.json"
    records = json.loads(snapshot.read_text(encoding="utf-8"))
    sources = [record["source"] for record in records]

    FacultyProfile.query.filter(
        FacultyProfile.source_url.in_(sources),
        FacultyProfile.reviewed_at.is_(None),
        FacultyProfile.is_verified.is_(False),
        FacultyProfile.is_source_listed.is_(False),
    ).update({"is_source_listed": True}, synchronize_session=False)

    email = os.environ.get("FACULTYHUB_ADMIN_EMAIL")
    password = os.environ.get("FACULTYHUB_ADMIN_PASSWORD")
    if email and password and not User.query.filter_by(email=email).first():
        db.session.add(User(
            username=email,
            email=email,
            password_hash=generate_password_hash(password),
            role="admin",
        ))

    db.session.commit()