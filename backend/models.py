from datetime import datetime

from backend.extensions import db


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    department = db.Column(db.String(100))


class FacultyProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        unique=True,
        nullable=False,
    )

    full_name = db.Column(db.String(150), nullable=False)
    designation = db.Column(db.String(100))
    department = db.Column(db.String(100))
    qualifications = db.Column(db.Text)
    research_interests = db.Column(db.Text)
    subjects_handled = db.Column(db.Text)
    source_url = db.Column(db.String(500))
    professional_activities = db.Column(db.Text)
    reviewed_at = db.Column(db.DateTime)
    is_source_listed = db.Column(db.Boolean, nullable=False, default=False)
    is_verified = db.Column(db.Boolean, default=False)
    faculty_id = db.Column(db.String(30), unique=True)
    photo_url = db.Column(db.String(500))
    specialization = db.Column(db.String(200))
    skills = db.Column(db.Text)
    certifications = db.Column(db.Text)
    memberships = db.Column(db.Text)
    is_demo = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )


class Department(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    head_faculty_id = db.Column(db.Integer, db.ForeignKey("faculty_profile.id"))


class Publication(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    faculty_id = db.Column(
        db.Integer,
        db.ForeignKey("faculty_profile.id"),
        nullable=False,
    )

    title = db.Column(db.String(250), nullable=False)
    journal = db.Column(db.String(200))
    publication_year = db.Column(db.Integer)
    doi = db.Column(db.String(150))
    publication_type = db.Column(db.String(50))


class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    faculty_id = db.Column(
        db.Integer,
        db.ForeignKey("faculty_profile.id"),
        nullable=False,
    )

    title = db.Column(db.String(250), nullable=False)
    description = db.Column(db.Text)
    funding_agency = db.Column(db.String(150))
    funding_amount = db.Column(db.Float)
    start_year = db.Column(db.Integer)
    end_year = db.Column(db.Integer)
    status = db.Column(db.String(50))


class TeachingExperience(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    faculty_id = db.Column(
        db.Integer,
        db.ForeignKey("faculty_profile.id"),
        nullable=False,
    )

    institution = db.Column(db.String(200), nullable=False)
    designation = db.Column(db.String(100))
    subject = db.Column(db.String(150))
    years_of_experience = db.Column(db.Float)
    start_year = db.Column(db.Integer)
    end_year = db.Column(db.Integer)


class Education(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    faculty_id = db.Column(
        db.Integer,
        db.ForeignKey("faculty_profile.id"),
        nullable=False,
    )

    degree = db.Column(db.String(150), nullable=False)
    specialization = db.Column(db.String(150))
    institution = db.Column(db.String(200))
    graduation_year = db.Column(db.Integer)


class Achievement(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    faculty_id = db.Column(
        db.Integer,
        db.ForeignKey("faculty_profile.id"),
        nullable=False,
    )

    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    awarding_organization = db.Column(db.String(200))
    achievement_year = db.Column(db.Integer)