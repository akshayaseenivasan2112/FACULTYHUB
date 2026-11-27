from flask import Blueprint, request, jsonify, session
from backend.extensions import db
from backend.models import FacultyProfile, Publication
from backend.decorators import role_required

publications = Blueprint("publications", __name__)

FIELDS = ["title", "journal", "publication_year", "doi", "publication_type"]


def pub_to_dict(p):
    result = {"id": p.id, "faculty_id": p.faculty_id}
    for field in FIELDS:
        result[field] = getattr(p, field)
    return result


def get_my_profile():
    return FacultyProfile.query.filter_by(user_id=session["user_id"]).first()


@publications.route("/", methods=["POST"])
@role_required("faculty")
def add_publication():
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    data = request.get_json()
    if not data or not data.get("title"):
        return jsonify({"message": "Title is required"}), 400

    pub = Publication(
        faculty_id=profile.id,
        **{field: data.get(field) for field in FIELDS}
    )
    db.session.add(pub)
    db.session.commit()

    return jsonify({
        "message": "Publication added successfully",
        "publication": pub_to_dict(pub)
    }), 201


@publications.route("/", methods=["GET"])
@role_required("faculty")
def list_publications():
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    pubs = Publication.query.filter_by(faculty_id=profile.id).all()
    return jsonify([pub_to_dict(p) for p in pubs]), 200


@publications.route("/<int:pub_id>", methods=["PUT"])
@role_required("faculty")
def update_publication(pub_id):
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    pub = Publication.query.filter_by(id=pub_id, faculty_id=profile.id).first()
    if not pub:
        return jsonify({"message": "Publication not found"}), 404

    data = request.get_json() or {}
    for field in FIELDS:
        if field in data:
            setattr(pub, field, data[field])

    db.session.commit()

    return jsonify({
        "message": "Publication updated successfully",
        "publication": pub_to_dict(pub)
    }), 200


@publications.route("/<int:pub_id>", methods=["DELETE"])
@role_required("faculty")
def delete_publication(pub_id):
    profile = get_my_profile()
    if not profile:
        return jsonify({"message": "Create your profile first"}), 404

    pub = Publication.query.filter_by(id=pub_id, faculty_id=profile.id).first()
    if not pub:
        return jsonify({"message": "Publication not found"}), 404

    db.session.delete(pub)
    db.session.commit()

    return jsonify({"message": "Publication deleted successfully"}), 200