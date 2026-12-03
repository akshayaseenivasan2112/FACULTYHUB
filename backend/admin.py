import csv
from datetime import datetime, timedelta
from io import StringIO

from flask import Blueprint, Response, jsonify, request, session
from sqlalchemy import false, func
from werkzeug.security import generate_password_hash

from backend.decorators import role_required
from backend.extensions import db
from backend.models import (
    Achievement,
    Department,
    Education,
    FacultyProfile,
    Project,
    Publication,
    TeachingExperience,
    User,
)

admin = Blueprint("admin", __name__)


def profile_summary(p):
    last_review = p.reviewed_at or p.updated_at or p.created_at
    status = "Official source" if p.is_source_listed else "Verification pending"
    if p.is_verified:
        review_due = not last_review or last_review <= datetime.utcnow() - timedelta(days=180)
        status = "Review due" if review_due else "Verified"

    return {
        "id": p.id,
        "faculty_id": p.faculty_id or "FH-{:04d}".format(p.id),
        "user_id": p.user_id,
        "full_name": p.full_name,
        "designation": p.designation,
        "department": p.department,
        "qualifications": p.qualifications,
        "research_interests": p.research_interests,
        "subjects_handled": p.subjects_handled,
        "is_verified": p.is_verified,
        "is_source_listed": p.is_source_listed,
        "review_status": status,
        "professional_activities": p.professional_activities,
        "source_url": p.source_url,
        "photo_url": p.photo_url,
    }


def scoped_profile_query():
    query = FacultyProfile.query
    if session.get("role") == "hod":
        user = db.session.get(User, session["user_id"])
        if not user or not user.department:
            return query.filter(false())
        query = query.filter_by(department=user.department)
    return query


@admin.route("/faculty", methods=["GET"])
@role_required("admin", "hod")
def list_faculty():
    profiles = scoped_profile_query().all()
    return jsonify([profile_summary(p) for p in profiles]), 200


@admin.get("/faculty/report.csv")
@role_required("admin", "hod")
def export_faculty():
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Faculty ID",
        "Name",
        "Designation",
        "Department",
        "Qualifications",
        "Research interests",
        "Subjects handled",
        "Professional activities",
        "Review status",
    ])
    keys = (
        "faculty_id",
        "full_name",
        "designation",
        "department",
        "qualifications",
        "research_interests",
        "subjects_handled",
        "professional_activities",
        "review_status",
    )

    def cell(value):
        text = value or ""
        if text.lstrip().startswith(("=", "+", "-", "@")) or text.startswith(("\t", "\r", "\n")):
            return "'" + text
        return text

    for profile in scoped_profile_query().order_by(FacultyProfile.full_name):
        summary = profile_summary(profile)
        writer.writerow([cell(summary[key]) for key in keys])

    return Response(
        "\ufeff" + output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=facultyhub-report.csv"},
    )


@admin.route("/faculty/<int:profile_id>", methods=["GET"])
@role_required("admin", "hod")
def faculty_detail(profile_id):
    p = scoped_profile_query().filter_by(id=profile_id).first()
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
    department = (data.get("department") or "").strip()

    if not username or not email or not password or not role:
        return jsonify({"message": "All fields are required"}), 400

    if role not in ["hod", "admin"]:
        return jsonify({"message": "Role must be hod or admin"}), 400
    if role == "hod" and not department:
        return jsonify({"message": "Department is required for HOD accounts"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"message": "Email already registered"}), 409

    user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(password),
        role=role,
        department=department if role == "hod" else None,
    )
    if role == "hod" and not Department.query.filter_by(name=department).first():
        db.session.add(Department(name=department))
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": f"{role} account created successfully"}), 201


@admin.route("/faculty/<int:profile_id>/verify", methods=["PUT"])
@role_required("admin", "hod")
def verify_faculty(profile_id):
    profile = scoped_profile_query().filter_by(id=profile_id).first()
    if not profile:
        return jsonify({"message": "Faculty profile not found"}), 404

    data = request.get_json() or {}
    verified = data.get("is_verified")
    if not isinstance(verified, bool):
        return jsonify({"message": "Select whether to verify the profile"}), 400

    if verified and not all((value or "").strip() for value in (
        profile.full_name,
        profile.designation,
        profile.department,
        profile.qualifications,
    )):
        return jsonify({
            "message": "Name, designation, department and qualifications are required before verification"
        }), 400

    profile.is_verified = verified
    profile.is_source_listed = False
    profile.reviewed_at = datetime.utcnow()
    db.session.commit()

    status = "verified" if profile.is_verified else "unverified"
    return jsonify({
        "message": f"Profile marked as {status}",
        "profile": profile_summary(profile),
    }), 200


def department_to_dict(department):
    head = db.session.get(FacultyProfile, department.head_faculty_id) if department.head_faculty_id else None
    if head and head.department != department.name:
        head = None
    if not head:
        profiles = FacultyProfile.query.filter_by(department=department.name).all()
        profiles.sort(key=lambda profile: (
            0 if (profile.designation or "").lower() == "professor" else 1,
            profile.full_name.lower(),
        ))
        head = profiles[0] if profiles else None
    return {
        "id": department.id,
        "name": department.name,
        "description": department.description,
        "head_faculty_id": head.id if head else None,
        "faculty_count": FacultyProfile.query.filter_by(department=department.name).count(),
        "head": {
            "id": head.id,
            "full_name": head.full_name,
            "designation": head.designation,
        } if head else None,
    }


def validate_department_head(head_id, department_name, previous_name=None):
    if head_id in (None, ""):
        return None
    try:
        profile_id = int(head_id)
    except (TypeError, ValueError):
        return False
    profile = db.session.get(FacultyProfile, profile_id)
    if not profile or profile.department not in (department_name, previous_name):
        return False
    return profile.id


@admin.route("/departments", methods=["GET"])
@role_required("admin")
def list_departments():
    departments = Department.query.order_by(Department.name.asc()).all()
    return jsonify([department_to_dict(item) for item in departments]), 200


@admin.route("/departments", methods=["POST"])
@role_required("admin")
def create_department():
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    description = (data.get("description") or "").strip()
    if not name:
        return jsonify({"message": "Department name is required"}), 400
    if Department.query.filter(func.lower(Department.name) == name.lower()).first():
        return jsonify({"message": "Department already exists"}), 409
    head_id = validate_department_head(data.get("head_faculty_id"), name)
    if head_id is False:
        return jsonify({"message": "The selected faculty member must belong to this department"}), 400
    department = Department(name=name, description=description or None, head_faculty_id=head_id)
    db.session.add(department)
    db.session.commit()
    return jsonify(department_to_dict(department)), 201


@admin.route("/departments/<int:department_id>", methods=["PUT"])
@role_required("admin")
def update_department(department_id):
    department = db.session.get(Department, department_id)
    if not department:
        return jsonify({"message": "Department not found"}), 404
    data = request.get_json() or {}
    name = (data.get("name", department.name) or "").strip()
    if not name:
        return jsonify({"message": "Department name is required"}), 400
    duplicate = Department.query.filter(
        func.lower(Department.name) == name.lower(),
        Department.id != department.id,
    ).first()
    if duplicate:
        return jsonify({"message": "Department already exists"}), 409
    previous_name = department.name
    requested_head = data.get("head_faculty_id", department.head_faculty_id)
    head_id = validate_department_head(requested_head, name, previous_name)
    if head_id is False:
        return jsonify({"message": "The selected faculty member must belong to this department"}), 400
    if name != previous_name:
        FacultyProfile.query.filter_by(department=previous_name).update(
            {"department": name}, synchronize_session=False
        )
        User.query.filter_by(department=previous_name).update(
            {"department": name}, synchronize_session=False
        )
        department.name = name
    if "description" in data:
        department.description = (data.get("description") or "").strip() or None
    if "head_faculty_id" in data:
        department.head_faculty_id = head_id
    db.session.commit()
    return jsonify(department_to_dict(department)), 200


@admin.route("/departments/<int:department_id>", methods=["DELETE"])
@role_required("admin")
def delete_department(department_id):
    department = db.session.get(Department, department_id)
    if not department:
        return jsonify({"message": "Department not found"}), 404
    if FacultyProfile.query.filter_by(department=department.name).first() or User.query.filter_by(
        department=department.name
    ).first():
        return jsonify({"message": "Reassign department faculty and HODs before deleting it"}), 409
    db.session.delete(department)
    db.session.commit()
    return jsonify({"message": "Department deleted successfully"}), 200