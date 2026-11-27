from flask import Blueprint, request, jsonify, session
from backend.extensions import db
from backend.models import FacultyProfile, TeachingExperience
from backend.decorators import role_required

teaching = Blueprint("teaching", __name__)

FIELDS = [
    "institution",
    "designation",
    "subject",
    "years_of_experience",
    "start_year",
    "end_year",
]


def exp_to_dict(t):
    result = {"id": t.id, "faculty_id": t.faculty_id}
    for field in FIELDS:
        result[field] = getattr(t, field)
    return result


def get_my_profile():
    return FacultyProfile.query.filter_by(user_id=session["user_id"]).first()


@teaching.route("/", methods=["POST"])
@role_required("faculty")
def add_experience():
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    data = request.get_json()
    if not data or not data.get("institution"):
        return jsonify({"message": "Institution is required"}), 400

    item = TeachingExperience(
        faculty_id=profile.id,
        **{field: data.get(field) for field in FIELDS}
    )
    db.session.add(item)
    db.session.commit()

    return jsonify({
        "message": "Teaching experience added successfully",
        "teaching_experience": exp_to_dict(item)
    }), 201


@teaching.route("/", methods=["GET"])
@role_required("faculty")
def list_experience():
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    items = TeachingExperience.query.filter_by(faculty_id=profile.id).all()
    return jsonify([exp_to_dict(t) for t in items]), 200


@teaching.route("/<int:exp_id>", methods=["PUT"])
@role_required("faculty")
def update_experience(exp_id):
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    item = TeachingExperience.query.filter_by(id=exp_id, faculty_id=profile.id).first()
    if not item:
        return jsonify({"message": "Teaching experience not found"}), 404

    data = request.get_json() or {}
    for field in FIELDS:
        if field in data:
            setattr(item, field, data[field])

    db.session.commit()

    return jsonify({
        "message": "Teaching experience updated successfully",
        "teaching_experience": exp_to_dict(item)
    }), 200


@teaching.route("/<int:exp_id>", methods=["DELETE"])
@role_required("faculty")
def delete_experience(exp_id):
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    item = TeachingExperience.query.filter_by(id=exp_id, faculty_id=profile.id).first()
    if not item:
        return jsonify({"message": "Teaching experience not found"}), 404

    db.session.delete(item)
    db.session.commit()

    return jsonify({"message": "Teaching experience deleted successfully"}), 200