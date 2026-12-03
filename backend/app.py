import os

from flask import Flask, redirect, send_from_directory

from backend.achievements import achievements
from backend.admin import admin
from backend.auth import auth
from backend.directory import directory
from backend.education import education
from backend.extensions import db
from backend.faculty import faculty
from backend.models import Department, FacultyProfile
from backend.projects import projects
from backend.publications import publications
from backend.teaching import teaching

app = Flask(__name__)

app.config["LOCAL_DEMO"] = os.environ.get("FACULTYHUB_LOCAL_DEMO") == "1"
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "sqlite:///facultyhub_demo.db" if app.config["LOCAL_DEMO"] else "sqlite:///facultyhub.db"
)
if app.config["LOCAL_DEMO"]:
    app.config.update(SESSION_COOKIE_NAME="facultyhub_demo_session", TRUSTED_HOSTS=["127.0.0.1", "localhost"])
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or os.urandom(32)

db.init_app(app)
app.register_blueprint(auth, url_prefix="/api/auth")
app.register_blueprint(faculty, url_prefix="/api/faculty")
app.register_blueprint(publications, url_prefix="/api/publications")
app.register_blueprint(projects, url_prefix="/api/projects")
app.register_blueprint(education, url_prefix="/api/education")
app.register_blueprint(teaching, url_prefix="/api/teaching")
app.register_blueprint(achievements, url_prefix="/api/achievements")
app.register_blueprint(admin, url_prefix="/api/admin")
app.register_blueprint(directory, url_prefix="/api/directory")

FRONTEND_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend"
)


@app.route("/")
def home():
    return redirect("/app/directory.html")


@app.route("/app/", defaults={"path": "index.html"})
@app.route("/app/<path:path>")
def serve_frontend(path):
    return send_from_directory(FRONTEND_DIR, path)


def initialize_database():
    """Create missing tables and add new optional fields to existing installations."""
    from sqlalchemy import inspect

    db.create_all()
    additions = {
        "user": {"department": "VARCHAR(100)"},
        "faculty_profile": {
            "is_verified": "BOOLEAN NOT NULL DEFAULT 0",
            "is_source_listed": "BOOLEAN NOT NULL DEFAULT 0",
            "faculty_id": "VARCHAR(30)",
            "photo_url": "VARCHAR(500)",
            "specialization": "VARCHAR(200)",
            "skills": "TEXT",
            "certifications": "TEXT",
            "memberships": "TEXT",
            "is_demo": "BOOLEAN NOT NULL DEFAULT 0",
            "created_at": "DATETIME",
            "updated_at": "DATETIME",
            "source_url": "VARCHAR(500)",
            "professional_activities": "TEXT",
            "reviewed_at": "DATETIME",
        },
    }

    inspector = inspect(db.engine)
    for table, columns in additions.items():
        existing = {column["name"] for column in inspector.get_columns(table)}
        for column, sql_type in columns.items():
            if column not in existing:
                db.session.execute(
                    db.text(f"ALTER TABLE {table} ADD COLUMN {column} {sql_type}")
                )
    db.session.commit()

    existing_departments = {
        name for (name,) in db.session.query(FacultyProfile.department).filter(
            FacultyProfile.department.isnot(None),
            FacultyProfile.department != "",
        ).distinct().all()
    }
    recorded_departments = {item.name for item in Department.query.all()}
    for name in existing_departments - recorded_departments:
        db.session.add(Department(name=name))
    db.session.commit()


if __name__ == "__main__":
    with app.app_context():
        initialize_database()
        print("DATABASE LOCATION:", db.engine.url)
        print("REGISTERED TABLES:", db.metadata.tables.keys())

    app.run(debug=True)