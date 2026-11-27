from flask import Blueprint, request, jsonify, session
from backend.extensions import db
from backend.models import FacultyProfile, Project
from backend.decorators import role_required

projects = Blueprint("projects", __name__)

FIELDS = [
    "title",
    "description",
    "funding_agency",
    "funding_amount",
    "start_year",
    "end_year",
    "status",
]


def project_to_dict(p):
    result = {"id": p.id, "faculty_id": p.faculty_id}
    for field in FIELDS:
        result[field] = getattr(p, field)
    return result


def get_my_profile():
    return FacultyProfile.query.filter_by(user_id=session["user_id"]).first()


@projects.route("/", methods=["POST"])
@role_required("faculty")
def add_project():
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    data = request.get_json()
    if not data or not data.get("title"):
        return jsonify({"message": "Title is required"}), 400

    project = Project(
        faculty_id=profile.id,
        **{field: data.get(field) for field in FIELDS}
    )
    db.session.add(project)
    db.session.commit()

    return jsonify({
        "message": "Project added successfully",
        "project": project_to_dict(project)
    }), 201


@projects.route("/", methods=["GET"])
@role_required("faculty")
def list_projects():
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    items = Project.query.filter_by(faculty_id=profile.id).all()
    return jsonify([project_to_dict(p) for p in items]), 200


@projects.route("/<int:project_id>", methods=["PUT"])
@role_required("faculty")
def update_project(project_id):
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    project = Project.query.filter_by(id=project_id, faculty_id=profile.id).first()
    if not project:
        return jsonify({"message": "Project not found"}), 404

    data = request.get_json() or {}
    for field in FIELDS:
        if field in data:
            setattr(project, field, data[field])

    db.session.commit()

    return jsonify({
        "message": "Project updated successfully",
        "project": project_to_dict(project)
    }), 200


@projects.route("/<int:project_id>", methods=["DELETE"])
@role_required("faculty")
def delete_project(project_id):
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    project = Project.query.filter_by(id=project_id, faculty_id=profile.id).first()
    if not project:
        return jsonify({"message": "Project not found"}), 404

    db.session.delete(project)
    db.session.commit()

    return jsonify({"message": "Project deleted successfully"}), 200