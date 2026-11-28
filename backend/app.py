from backend.auth import auth
from backend.faculty import faculty
from backend.publications import publications
from backend.projects import projects
from backend.education import education
from backend.teaching import teaching
from backend.achievements import achievements
from backend.admin import admin
from flask import Flask
from backend.extensions import db
from backend.models import User, FacultyProfile, Publication, Project, TeachingExperience, Education, Achievement
app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///facultyhub.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "facultyhub-dev-secret-key"

db.init_app(app)
app.register_blueprint(auth, url_prefix="/api/auth")
app.register_blueprint(faculty, url_prefix="/api/faculty")
app.register_blueprint(publications, url_prefix="/api/publications")
app.register_blueprint(projects, url_prefix="/api/projects")
app.register_blueprint(education, url_prefix="/api/education")
app.register_blueprint(teaching, url_prefix="/api/teaching")
app.register_blueprint(achievements, url_prefix="/api/achievements")
app.register_blueprint(admin, url_prefix="/api/admin")

@app.route("/")
def home():
    return "Welcome to FacultyHub! Database connected successfully."

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        print("DATABASE LOCATION:", db.engine.url)
        print("REGISTERED TABLES:", db.metadata.tables.keys())

    app.run(debug=True)