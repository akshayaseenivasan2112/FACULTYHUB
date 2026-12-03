from collections import defaultdict
import math

from backend.expertise import rank
from flask import Blueprint, jsonify, request, session
from sqlalchemy import false, func

from backend.decorators import login_required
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

directory = Blueprint("directory", __name__)


def _scope(query):
    user = db.session.get(User, session["user_id"]) if session.get("user_id") else None
    if user and user.role == "hod":
        if not user.department:
            return query.filter(false())
        query = query.filter(FacultyProfile.department == user.department)
    return query


def _date(value):
    return value.isoformat() if value else None


def _experience_map(profile_ids):
    if not profile_ids:
        return {}
    rows = (
        db.session.query(
            TeachingExperience.faculty_id,
            func.coalesce(func.sum(TeachingExperience.years_of_experience), 0),
        )
        .filter(TeachingExperience.faculty_id.in_(profile_ids))
        .group_by(TeachingExperience.faculty_id)
        .all()
    )
    return {profile_id: round(float(years), 1) for profile_id, years in rows}


def _institutions_map(profile_ids):
    rows = (
        db.session.query(TeachingExperience.faculty_id, TeachingExperience.institution)
        .filter(
            TeachingExperience.faculty_id.in_(profile_ids),
            TeachingExperience.institution.isnot(None),
            TeachingExperience.end_year.isnot(None),
        )
        .all()
    ) if profile_ids else []
    institutions = {}
    for profile_id, institution in rows:
        institutions.setdefault(profile_id, set()).add(institution)
    return {profile_id: sorted(names) for profile_id, names in institutions.items()}


def _profile_summary(profile, user, years, institutions=None):
    if institutions is None:
        institutions = sorted({
            item.institution
            for item in TeachingExperience.query.filter_by(faculty_id=profile.id).all()
            if item.institution and item.end_year is not None
        })
    else:
        institutions = institutions.get(profile.id, [])
    return {
        "id": profile.id,
        "faculty_id": profile.faculty_id or "FH-{:04d}".format(profile.id),
        "full_name": profile.full_name,
        "email": user.email if user else "",
        "photo_url": profile.photo_url,
        "source_url": profile.source_url,
        "professional_activities": profile.professional_activities,
        "designation": profile.designation,
        "department": profile.department,
        "qualifications": profile.qualifications,
        "specialization": profile.specialization,
        "research_interests": profile.research_interests,
        "subjects_handled": profile.subjects_handled,
        "skills": profile.skills,
        "certifications": profile.certifications,
        "memberships": profile.memberships,
        "previous_institutions": institutions,
        "years_of_experience": years,
        "is_verified": bool(profile.is_verified),
        "is_demo": bool(profile.is_demo),
        "created_at": _date(profile.created_at),
        "updated_at": _date(profile.updated_at),
    }


def _profiles(public=False):
    if public or session.get("role") not in ("admin", "hod"):
        return FacultyProfile.query.filter(
            FacultyProfile.is_verified.is_(True) | FacultyProfile.is_source_listed.is_(True),
            FacultyProfile.is_demo.is_(False),
        )
    return _scope(FacultyProfile.query)


def _rank_profiles(profiles, query):
    ids = [profile.id for profile in profiles]
    related = defaultdict(list)
    sources = [(TeachingExperience, TeachingExperience.subject, "Teaching", 13),
               (Publication, Publication.title, "Publication", 5),
               (Project, Project.title, "Project", 6)]
    for model, column, label, weight in sources:
        for profile_id, value in db.session.query(model.faculty_id, column).filter(model.faculty_id.in_(ids)):
            related[profile_id].append((label, weight, value))
    def evidence(profile):
        return [("Name", 17, profile.full_name), ("Research interests", 15, profile.research_interests),
                ("Subjects handled", 13, profile.subjects_handled), ("Specialization", 12, profile.specialization),
                ("Department", 4, profile.department), ("Qualifications", 3, profile.qualifications),
                ("Designation", 3, profile.designation), *related[profile.id]]
    return rank(profiles, query, evidence)


def _department_records():
    query = Department.query
    if session.get("role") == "hod":
        user = db.session.get(User, session["user_id"])
        if not user or not user.department:
            return query.filter(false())
        query = query.filter_by(name=user.department)
    return query


@directory.route("/faculty", methods=["GET"])
@login_required
def list_faculty():
    return _list_faculty()


@directory.get("/public/faculty")
def public_faculty():
    return _list_faculty(public=True)


def _list_faculty(public=False):
    query = _profiles(public).order_by(FacultyProfile.full_name.asc())
    search = (request.args.get("q") or "").strip()[:160]
    department = (request.args.get("department") or "").strip()
    designation = (request.args.get("designation") or "").strip()
    if department:
        query = query.filter(FacultyProfile.department == department)
    if designation:
        query = query.filter(FacultyProfile.designation == designation)

    profiles = query.all()
    ids = [profile.id for profile in profiles]
    years = _experience_map(ids)
    institutions = _institutions_map(ids)
    try:
        minimum = float(request.args.get("min_years", 0))
        maximum = float(request.args.get("max_years", 1000))
    except ValueError:
        return jsonify({"message": "Experience filters must be numeric"}), 400
    if not math.isfinite(minimum) or not math.isfinite(maximum) or minimum < 0 or minimum > maximum:
        return jsonify({"message": "Invalid experience range"}), 400
    profiles = [
        profile for profile in profiles
        if minimum <= years.get(profile.id, 0) <= maximum
    ]
    matches = _rank_profiles(profiles, search) if search else [(profile, "") for profile in profiles]
    users = {} if public else {
        user.id: user for user in User.query.filter(User.id.in_([profile.user_id for profile, _ in matches]))
    }
    return jsonify([
        {**_profile_summary(profile, users.get(profile.user_id), years.get(profile.id, 0), institutions),
         "matched_field": match}
        for profile, match in matches[:500]
    ]), 200


@directory.route("/faculty/<int:profile_id>", methods=["GET"])
@login_required
def faculty_detail(profile_id):
    return _faculty_detail(profile_id)


@directory.get("/public/faculty/<int:profile_id>")
def public_faculty_detail(profile_id):
    return _faculty_detail(profile_id, public=True)


def _faculty_detail(profile_id, public=False):
    profile = _profiles(public).filter_by(id=profile_id).first()
    if not profile:
        return jsonify({"message": "Faculty profile not found"}), 404
    user = None if public else db.session.get(User, profile.user_id)
    result = _profile_summary(profile, user, _experience_map([profile.id]).get(profile.id, 0))
    result.update({
        "education": [
            {
                "degree": item.degree,
                "specialization": item.specialization,
                "institution": item.institution,
                "graduation_year": item.graduation_year,
            }
            for item in Education.query.filter_by(faculty_id=profile.id).order_by(
                Education.graduation_year.desc()
            ).all()
        ],
        "teaching_experience": [
            {
                "institution": item.institution,
                "designation": item.designation,
                "subject": item.subject,
                "years_of_experience": item.years_of_experience,
                "start_year": item.start_year,
                "end_year": item.end_year,
            }
            for item in TeachingExperience.query.filter_by(faculty_id=profile.id).order_by(
                TeachingExperience.start_year.desc()
            ).all()
        ],
        "publications": [
            {
                "id": item.id,
                "title": item.title,
                "journal": item.journal,
                "publication_year": item.publication_year,
                "doi": item.doi,
                "publication_type": item.publication_type,
                "authors": [profile.full_name],
            }
            for item in Publication.query.filter_by(faculty_id=profile.id).order_by(
                Publication.publication_year.desc()
            ).all()
        ],
        "projects": [
            {
                "title": item.title,
                "description": item.description,
                "funding_agency": item.funding_agency,
                "start_year": item.start_year,
                "end_year": item.end_year,
                "status": item.status,
            }
            for item in Project.query.filter_by(faculty_id=profile.id).all()
        ],
        "achievements": [
            {
                "title": item.title,
                "description": item.description,
                "awarding_organization": item.awarding_organization,
                "achievement_year": item.achievement_year,
            }
            for item in Achievement.query.filter_by(faculty_id=profile.id).all()
        ],
    })
    return jsonify(result), 200


@directory.route("/departments", methods=["GET"])
@login_required
def list_departments():
    profiles = _profiles().order_by(FacultyProfile.department.asc()).all()
    grouped = {}
    for profile in profiles:
        if not profile.department:
            continue
        grouped.setdefault(profile.department, []).append(profile)
    department_names = set(grouped)
    department_names.update(
        item.name for item in _department_records().order_by(Department.name.asc()).all()
    )
    department_records = {
        item.name: item for item in _department_records().filter(
            Department.name.in_(department_names)
        ).all()
    } if department_names else {}
    departments = []
    for name in sorted(department_names):
        faculty_profiles = grouped.get(name, [])
        faculty_profiles.sort(key=lambda profile: (
            0 if (profile.designation or "").lower() == "professor" else 1,
            profile.full_name.lower(),
        ))
        department_record = department_records.get(name)
        selected_head = next(
            (item for item in faculty_profiles
             if department_record and item.id == department_record.head_faculty_id),
            None,
        )
        head = selected_head or (faculty_profiles[0] if faculty_profiles else None)
        departments.append({
            "name": name,
            "faculty_count": len(faculty_profiles),
            "description": department_record.description if department_record else None,
            "head": {
                "id": head.id,
                "full_name": head.full_name,
                "designation": head.designation,
            } if head else None,
            "faculty": [
                {"id": item.id, "full_name": item.full_name, "designation": item.designation}
                for item in faculty_profiles
            ],
        })
    return jsonify(departments), 200


@directory.route("/publications", methods=["GET"])
@login_required
def list_publications():
    allowed_ids = [profile.id for profile in _profiles().all()]
    if not allowed_ids:
        return jsonify([]), 200
    rows = (
        Publication.query.join(FacultyProfile, Publication.faculty_id == FacultyProfile.id)
        .filter(Publication.faculty_id.in_(allowed_ids))
        .order_by(Publication.publication_year.desc(), Publication.title.asc())
        .limit(500)
        .all()
    )
    authors = {
        profile.id: profile
        for profile in FacultyProfile.query.filter(FacultyProfile.id.in_(
            {item.faculty_id for item in rows}
        )).all()
    }
    return jsonify([
        {
            "id": item.id,
            "title": item.title,
            "journal": item.journal,
            "publication_year": item.publication_year,
            "publication_type": item.publication_type,
            "doi": item.doi,
            "research_interests": authors[item.faculty_id].research_interests,
            "author": authors[item.faculty_id].full_name,
            "faculty_id": item.faculty_id,
            "faculty_name": authors[item.faculty_id].full_name,
        }
        for item in rows
    ]), 200


@directory.route("/dashboard", methods=["GET"])
@login_required
def dashboard_stats():
    profiles = _profiles()
    total = profiles.count()
    unverified = profiles.filter(
        (FacultyProfile.is_verified.is_(False)) | (FacultyProfile.is_verified.is_(None))
    ).count()
    designation = func.lower(func.coalesce(FacultyProfile.designation, ""))
    professors = profiles.filter(
        designation.like("%professor%"),
        ~designation.like("%assistant%"),
        ~designation.like("%associate%"),
    ).count()
    assistant_professors = profiles.filter(designation.like("%assistant professor%")).count()
    department_names = {
        item[0] for item in profiles.with_entities(FacultyProfile.department).filter(
        FacultyProfile.department.isnot(None),
        FacultyProfile.department != "",
        ).distinct().all()
    }
    department_names.update(item.name for item in _department_records().all())
    department_count = len(department_names)
    profile_rows = profiles.order_by(
        func.coalesce(FacultyProfile.updated_at, FacultyProfile.created_at).desc(),
        FacultyProfile.id.desc(),
    ).limit(8).all()
    profile_ids = [profile.id for profile in profile_rows]
    years = _experience_map(profile_ids)
    institutions = _institutions_map(profile_ids)
    users = {
        user.id: user for user in User.query.filter(
            User.id.in_([profile.user_id for profile in profile_rows])
        ).all()
    } if profile_rows else {}

    distribution_rows = (
        profiles.with_entities(FacultyProfile.department, func.count(FacultyProfile.id))
        .filter(FacultyProfile.department.isnot(None), FacultyProfile.department != "")
        .group_by(FacultyProfile.department)
        .order_by(FacultyProfile.department.asc())
        .all()
    )
    recent = []
    for profile in profile_rows:
        created = profile.created_at and profile.updated_at and (
            abs((profile.updated_at - profile.created_at).total_seconds()) < 2
        )
        recent.append({
            "id": profile.id,
            "faculty_id": profile.faculty_id or "FH-{:04d}".format(profile.id),
            "full_name": profile.full_name,
            "department": profile.department,
            "activity": "Profile added" if created else "Profile updated",
            "occurred_at": _date(profile.updated_at or profile.created_at),
        })
    return jsonify({
        "total_faculty": total,
        "department_count": department_count,
        "professor_count": professors,
        "assistant_professor_count": assistant_professors,
        "pending_approvals": unverified,
        "department_distribution": [
            {"department": name, "count": count} for name, count in distribution_rows
        ],
        "recent_profiles": [
            _profile_summary(
                profile,
                users.get(profile.user_id),
                years.get(profile.id, 0),
                institutions,
            )
            for profile in profile_rows
        ],
        "recent_activity": recent,
    }), 200
