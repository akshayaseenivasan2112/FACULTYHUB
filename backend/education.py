from flask import Blueprint, request, jsonify, session
from backend.extensions import db
from backend.models import FacultyProfile, Education
from backend.decorators import role_required

education = Blueprint("education", __name__)

FIELDS = ["degree", "specialization", "institution", "graduation_year"]


def edu_to_dict(e):
    result = {"id": e.id, "faculty_id": e.faculty_id}
    for field in FIELDS:
        result[field] = getattr(e, field)
    return result


def get_my_profile():
    return FacultyProfile.query.filter_by(user_id=session["user_id"]).first()


@education.route("/", methods=["POST"])
@role_required("faculty")
def add_education():
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    data = request.get_json()
    if not data or not data.get("degree"):
        return jsonify({"message": "Degree is required"}), 400

    item = Education(
        faculty_id=profile.id,
        **{field: data.get(field) for field in FIELDS}
    )
    db.session.add(item)
    db.session.commit()

    return jsonify({
        "message": "Education added successfully",
        "education": edu_to_dict(item)
    }), 201


@education.route("/", methods=["GET"])
@role_required("faculty")
def list_education():
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    items = Education.query.filter_by(faculty_id=profile.id).all()
    return jsonify([edu_to_dict(e) for e in items]), 200


@education.route("/<int:edu_id>", methods=["PUT"])
@role_required("faculty")
def update_education(edu_id):
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    item = Education.query.filter_by(id=edu_id, faculty_id=profile.id).first()
    if not item:
        return jsonify({"message": "Education not found"}), 404

    data = request.get_json() or {}
    for field in FIELDS:
        if field in data:
            setattr(item, field, data[field])

    db.session.commit()

    return jsonify({
        "message": "Education updated successfully",
        "education": edu_to_dict(item)
    }), 200


@education.route("/<int:edu_id>", methods=["DELETE"])
@role_required("faculty")
def delete_education(edu_id):
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    item = Education.query.filter_by(id=edu_id, faculty_id=profile.id).first()
    if not item:
        return jsonify({"message": "Education not found"}), 404

    db.session.delete(item)
    db.session.commit()

    return jsonify({"message": "Education deleted successfully"}), 200