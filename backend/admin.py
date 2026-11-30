from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash
from backend.extensions import db
from backend.models import User, FacultyProfile
from backend.decorators import role_required

admin = Blueprint("admin", __name__)


@admin.route("/faculty", methods=["GET"])
@role_required("admin", "hod")
def list_faculty():
    profiles = FacultyProfile.query.all()
    return jsonify([
        {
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
        for p in profiles
    ]), 200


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