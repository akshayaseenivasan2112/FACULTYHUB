from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash
from backend.extensions import db
from backend.models import (
    User,
    FacultyProfile,
    Publication,
    Project,
    TeachingExperience,
    Education,
    Achievement,
)
from backend.decorators import role_required

admin = Blueprint("admin", __name__)


def profile_summary(p):
    return {
        "id": p.id,
        "user_id": p.user_id,
        "full_name": p.full_name,
        "designation": p.designation,
        "department": p.department,
        "qualifications": p.qualifications,
        "research_interests": p.research_interests,
        "subjects_handled": p.subjects_handled,
        "is_verified": p.is_verified,
    }


@admin.route("/faculty", methods=["GET"])
@role_required("admin", "hod")
def list_faculty():
    profiles = FacultyProfile.query.all()
    return jsonify([profile_summary(p) for p in profiles]), 200


@admin.route("/faculty/<int:profile_id>", methods=["GET"])
@role_required("admin", "hod")
def faculty_detail(profile_id):
    p = FacultyProfile.query.get(profile_id)

    if not p:
        return jsonify({"message": "Faculty profile not found"}), 404

    result = profile_summary(p)

    result["publications"] = [
        {
            "id": x.id,
            "title": x.title,
            "journal": x.journal,
            "publication_year": x.publication_year,
            "doi": x.doi,
            "publication_type": x.publication_type,
        }
        for x in Publication.query.filter_by(faculty_id=p.id).all()
    ]

    result["projects"] = [
        {
            "id": x.id,
            "title": x.title,
            "description": x.description,
            "funding_agency": x.funding_agency,
            "funding_amount": x.funding_amount,
            "start_year": x.start_year,
            "end_year": x.end_year,
            "status": x.status,
        }
        for x in Project.query.filter_by(faculty_id=p.id).all()
    ]

    result["education"] = [
        {
            "id": x.id,
            "degree": x.degree,
            "specialization": x.specialization,
            "institution": x.institution,
            "graduation_year": x.graduation_year,
        }
        for x in Education.query.filter_by(faculty_id=p.id).all()
    ]

    result["teaching_experience"] = [
        {
            "id": x.id,
            "institution": x.institution,
            "designation": x.designation,
            "subject": x.subject,
            "years_of_experience": x.years_of_experience,
            "start_year": x.start_year,
            "end_year": x.end_year,
        }
        for x in TeachingExperience.query.filter_by(faculty_id=p.id).all()
    ]

    result["achievements"] = [
        {
            "id": x.id,
            "title": x.title,
            "description": x.description,
            "awarding_organization": x.awarding_organization,
            "achievement_year": x.achievement_year,
        }
        for x in Achievement.query.filter_by(faculty_id=p.id).all()
    ]

    return jsonify(result), 200


@admin.route("/users", methods=["POST"])
@role_required("admin")
def create_user():
    data = request.get_json()

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role")

    if not username or not email or not password or not role:
        return jsonify({"message": "All fields are required"}), 400

    if role not in ["hod", "admin"]:
        return jsonify({"message": "Role must be hod or admin"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"message": "Email already registered"}), 409

    user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(password),
        role=role,
    )
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": f"{role} account created successfully"}), 201


@admin.route("/faculty/<int:profile_id>/verify", methods=["PUT"])
@role_required("admin", "hod")
def verify_faculty(profile_id):
    profile = FacultyProfile.query.get(profile_id)

    if not profile:
        return jsonify({"message": "Faculty profile not found"}), 404

    data = request.get_json() or {}
    profile.is_verified = bool(data.get("is_verified", True))
    db.session.commit()

    status = "verified" if profile.is_verified else "unverified"
    return jsonify({"message": f"Profile marked as {status}"}), 200