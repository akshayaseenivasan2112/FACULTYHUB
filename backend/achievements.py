from flask import Blueprint, request, jsonify, session
from backend.extensions import db
from backend.models import FacultyProfile, Achievement
from backend.decorators import role_required

achievements = Blueprint("achievements", __name__)

FIELDS = ["title", "description", "awarding_organization", "achievement_year"]


def ach_to_dict(a):
    result = {"id": a.id, "faculty_id": a.faculty_id}
    for field in FIELDS:
        result[field] = getattr(a, field)
    return result


def get_my_profile():
    return FacultyProfile.query.filter_by(user_id=session["user_id"]).first()


@achievements.route("/", methods=["POST"])
@role_required("faculty")
def add_achievement():
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    data = request.get_json()
    if not data or not data.get("title"):
        return jsonify({"message": "Title is required"}), 400

    item = Achievement(
        faculty_id=profile.id,
        **{field: data.get(field) for field in FIELDS}
    )
    db.session.add(item)
    db.session.commit()

    return jsonify({
        "message": "Achievement added successfully",
        "achievement": ach_to_dict(item)
    }), 201


@achievements.route("/", methods=["GET"])
@role_required("faculty")
def list_achievements():
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    items = Achievement.query.filter_by(faculty_id=profile.id).all()
    return jsonify([ach_to_dict(a) for a in items]), 200


@achievements.route("/<int:ach_id>", methods=["PUT"])
@role_required("faculty")
def update_achievement(ach_id):
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    item = Achievement.query.filter_by(id=ach_id, faculty_id=profile.id).first()
    if not item:
        return jsonify({"message": "Achievement not found"}), 404

    data = request.get_json() or {}
    for field in FIELDS:
        if field in data:
            setattr(item, field, data[field])

    db.session.commit()

    return jsonify({
        "message": "Achievement updated successfully",
        "achievement": ach_to_dict(item)
    }), 200


@achievements.route("/<int:ach_id>", methods=["DELETE"])
@role_required("faculty")
def delete_achievement(ach_id):
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    item = Achievement.query.filter_by(id=ach_id, faculty_id=profile.id).first()
    if not item:
        return jsonify({"message": "Achievement not found"}), 404

    db.session.delete(item)
    db.session.commit()

    return jsonify({"message": "Achievement deleted successfully"}), 200