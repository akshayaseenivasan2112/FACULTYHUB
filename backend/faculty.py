from flask import Blueprint, request, jsonify, session
from backend.extensions import db
from backend.models import FacultyProfile
from backend.decorators import role_required

faculty = Blueprint("faculty", __name__)

FIELDS = [
    "full_name",
    "designation",
    "department",
    "qualifications",
    "research_interests",
    "subjects_handled",
]


def profile_to_dict(p):
    result = {"id": p.id, "user_id": p.user_id}
    for field in FIELDS:
        result[field] = getattr(p, field)
    return result


@faculty.route("/profile", methods=["POST"])
@role_required("faculty")
def create_profile():
    if FacultyProfile.query.filter_by(user_id=session["user_id"]).first():
        return jsonify({"message": "Profile already exists"}), 409

    data = request.get_json()

    if not data or not data.get("full_name"):
        return jsonify({"message": "Full name is required"}), 400

    profile = FacultyProfile(
        user_id=session["user_id"],
        **{field: data.get(field) for field in FIELDS}
    )

    db.session.add(profile)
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
            setattr(profile, field, data[field])

    db.session.commit()

    return jsonify({
        "message": "Profile updated successfully",
        "profile": profile_to_dict(profile)
    }), 200