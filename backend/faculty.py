from flask import Blueprint, request, jsonify, session
from backend.extensions import db
from backend.models import Department, FacultyProfile
from backend.decorators import role_required

faculty = Blueprint("faculty", __name__)

FIELDS = [
    "full_name",
    "designation",
    "department",
    "qualifications",
    "research_interests",
    "subjects_handled",
    "photo_url",
    "specialization",
    "skills",
    "certifications",
    "memberships",
    "professional_activities",
]


def profile_to_dict(p):
    result = {
        "id": p.id,
        "faculty_id": p.faculty_id or "FH-{:04d}".format(p.id),
        "user_id": p.user_id,
        "is_demo": bool(p.is_demo),
        "is_verified": bool(p.is_verified),
    }
    for field in FIELDS:
        result[field] = getattr(p, field)
    return result


def ensure_department(name):
    if name and not Department.query.filter_by(name=name).first():
        db.session.add(Department(name=name))


@faculty.route("/profile", methods=["POST"])
@role_required("faculty")
def create_profile():
    if FacultyProfile.query.filter_by(user_id=session["user_id"]).first():
        return jsonify({"message": "Profile already exists"}), 409

    data = request.get_json()

    if not isinstance(data, dict) or not isinstance(data.get("full_name"), str) or not data["full_name"].strip():
        return jsonify({"message": "Full name is required"}), 400

    profile = FacultyProfile(
        user_id=session["user_id"],
        **{field: data.get(field) for field in FIELDS}
    )
    ensure_department(profile.department)

    db.session.add(profile)
    db.session.commit()
    profile.faculty_id = "FH{}-{:04d}".format(
        profile.created_at.year if profile.created_at else 2026,
        profile.id,
    )
    db.session.commit()

    return jsonify({
        "message": "Profile created successfully",
        "profile": profile_to_dict(profile)
    }), 201


@faculty.route("/profile", methods=["GET"])
@role_required("faculty")
def view_profile():
    profile = FacultyProfile.query.filter_by(user_id=session["user_id"]).first()

    if not profile:
        return jsonify({"message": "Profile not found"}), 404

    return jsonify(profile_to_dict(profile)), 200


@faculty.route("/profile", methods=["PUT"])
@role_required("faculty")
def update_profile():
    profile = FacultyProfile.query.filter_by(user_id=session["user_id"]).first()

    if not profile:
        return jsonify({"message": "Profile not found"}), 404

    data = request.get_json() or {}

    for field in FIELDS:
        if field in data:
            if field == "full_name" and (not isinstance(data[field], str) or not data[field].strip()):
                return jsonify({"message": "Full name is required"}), 400
            if data[field] != getattr(profile, field):
                profile.is_verified = False
            setattr(profile, field, data[field])
    if "department" in data:
        ensure_department(profile.department)

    db.session.commit()

    return jsonify({
        "message": "Profile updated successfully",
        "profile": profile_to_dict(profile)
    }), 200