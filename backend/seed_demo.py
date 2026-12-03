"""Seed fictional FacultyHub profiles for local demonstrations."""

from werkzeug.security import generate_password_hash

from backend.extensions import db
from backend.models import Department, Education, FacultyProfile, Publication, TeachingExperience, User


DEMO_PASSWORD = "FacultyHubDemo2026!"

FACULTY = [
    ("Ananya Iyer", "Computer Science and Engineering", "Professor", 18, "Artificial intelligence", "Machine learning; Data mining", "AI, Python, data science", "NPTEL AI; AWS Educator", "IEEE; ACM", "Explainable AI for academic advising", "International Journal of Intelligent Systems", "IIT Madras"),
    ("Rohan Mehta", "Computer Science and Engineering", "Associate Professor", 12, "Cybersecurity", "Network security; Privacy engineering", "Network security, Python, Linux", "CEH; CompTIA Security+", "IEEE; ACM", "Privacy-aware anomaly detection in campus networks", "Journal of Information Security", "PES University"),
    ("Kavya Narayanan", "Computer Science and Engineering", "Assistant Professor", 7, "Cloud computing", "Distributed systems; Cloud-native platforms", "Kubernetes, Java, cloud computing", "AWS Solutions Architect", "CSI; IEEE", "Energy-efficient scheduling for edge clouds", "Computing and Informatics", "VIT Vellore"),
    ("Arjun Rao", "Computer Science and Engineering", "Assistant Professor", 5, "Data engineering", "Big data; Knowledge graphs", "SQL, Spark, data visualization", "Google Data Analytics", "ACM; CSI", "Knowledge graphs for institutional research discovery", "International Journal of Data Science", "Amrita Vishwa Vidyapeetham"),
    ("Meera Krishnan", "Information Technology", "Professor", 21, "Human-computer interaction", "Accessible design; Learning technologies", "UX research, accessibility, web development", "CPACC; NPTEL HCI", "IEEE; UXPA", "Inclusive interfaces for digital learning", "International Journal of Human-Computer Studies", "Anna University"),
    ("Vikram Patel", "Information Technology", "Associate Professor", 13, "Software engineering", "Software quality; DevOps", "Java, testing, CI/CD", "ISTQB Advanced; Azure Fundamentals", "IEEE; CSI", "Automated quality signals for agile software teams", "Software Quality Journal", "SRM Institute of Science and Technology"),
    ("Nisha Thomas", "Information Technology", "Assistant Professor", 8, "Information systems", "Digital governance; Process mining", "Python, process mining, analytics", "SAP Certified Associate", "AIS; CSI", "Process mining for transparent public services", "Information Systems Frontiers", "Christ University"),
    ("Siddharth Menon", "Electronics and Communication Engineering", "Professor", 20, "Embedded systems", "IoT; Low-power design", "Embedded C, FPGA, IoT", "Arm Accredited Engineer", "IEEE; IETE", "Low-power sensor networks for environmental monitoring", "IEEE Sensors Journal", "NIT Calicut"),
    ("Aditi Shah", "Electronics and Communication Engineering", "Associate Professor", 11, "Wireless communications", "5G; Signal processing", "MATLAB, communications, DSP", "NPTEL 5G Networks", "IEEE; IETE", "Adaptive beamforming for reliable rural connectivity", "Wireless Personal Communications", "Gujarat Technological University"),
    ("Farhan Ali", "Electronics and Communication Engineering", "Assistant Professor", 6, "VLSI design", "Semiconductor devices; ASIC design", "Verilog, RTL, FPGA", "Cadence Design Systems", "IEEE; VLSI Society of India", "Low-power arithmetic units for edge devices", "Microelectronics Journal", "Manipal Institute of Technology"),
    ("Divya Suresh", "Mechanical Engineering", "Professor", 22, "Thermal engineering", "Renewable energy; Heat transfer", "CFD, thermodynamics, ANSYS", "Certified Energy Auditor", "ASME; ISTE", "Thermal storage materials for solar-assisted cooling", "Applied Thermal Engineering", "NIT Tiruchirappalli"),
    ("Karthik Subramanian", "Mechanical Engineering", "Associate Professor", 14, "Manufacturing systems", "Additive manufacturing; Materials", "CAD/CAM, 3D printing, metrology", "Autodesk Certified Professional", "ASME; SME", "Process optimization for sustainable metal additive manufacturing", "Journal of Manufacturing Processes", "PSG College of Technology"),
    ("Leela Menon", "Mechanical Engineering", "Assistant Professor", 7, "Robotics", "Mechatronics; Human-robot interaction", "ROS, Python, CAD", "ROS Industrial", "IEEE Robotics; ISTE", "Collaborative robotic inspection for small manufacturers", "Robotics and Computer-Integrated Manufacturing", "Amrita Vishwa Vidyapeetham"),
    ("Pranav Desai", "Mathematics", "Professor", 24, "Applied mathematics", "Optimization; Numerical analysis", "MATLAB, optimization, Python", "NPTEL Optimization", "IMS; SIAM", "Robust optimization methods for uncertain transport networks", "Applied Mathematics and Computation", "University of Pune"),
    ("Sana Qureshi", "Mathematics", "Associate Professor", 12, "Statistics", "Bayesian inference; Biostatistics", "R, statistics, data analysis", "SAS Certified Specialist", "IMS; ISI", "Bayesian models for longitudinal health data", "Journal of Applied Statistics", "Osmania University"),
    ("Gautam Bose", "Physics", "Professor", 19, "Materials physics", "Nanomaterials; Photonics", "Spectroscopy, Python, materials characterization", "NPTEL Nanotechnology", "Indian Physics Association; SPIE", "Optical properties of sustainable nanocomposites", "Materials Research Bulletin", "Jadavpur University"),
    ("Ishita Sen", "Physics", "Associate Professor", 10, "Condensed matter physics", "Quantum materials; Thin films", "X-ray diffraction, thin-film deposition", "UGC Refresher Programme", "Indian Physics Association; MRSI", "Structure-property relations in functional thin films", "Journal of Applied Physics", "University of Calcutta"),
    ("Naveen Kulkarni", "Information Technology", "Assistant Professor", 4, "Machine learning", "Responsible AI; Natural language processing", "Python, NLP, PyTorch", "Microsoft Azure AI Fundamentals", "ACM; CSI", "Reliable language models for regional academic archives", "Applied Computing and Informatics", "KLE Technological University"),
]


def seed_demo_data():
    password_hash = generate_password_hash(DEMO_PASSWORD)
    added = 0
    for index, record in enumerate(FACULTY, 1):
        (
            full_name, department, designation, years, specialization, subjects,
            skills, certifications, memberships, title, journal, previous,
        ) = record
        slug = full_name.lower().replace(" ", ".")
        email = "{}@example.com".format(slug)
        user = User.query.filter_by(email=email).first()
        if user and user.role != "faculty":
            continue
        if not user:
            user = User(
                username="demo-" + slug,
                email=email,
                password_hash=password_hash,
                role="faculty",
            )
            db.session.add(user)
            db.session.flush()
        existing = FacultyProfile.query.filter_by(user_id=user.id).first()
        if existing:
            continue

        undergraduate, postgraduate = (
            ("B.Sc.", "M.Sc.") if department in ("Mathematics", "Physics")
            else ("B.Tech", "M.Tech")
        )
        profile = FacultyProfile(
            user_id=user.id,
            faculty_id="FH26-{:03d}".format(index),
            full_name=full_name,
            designation=designation,
            department=department,
            qualifications="{}; {}; Ph.D. in {}".format(
                undergraduate, postgraduate, specialization
            ),
            specialization=specialization,
            research_interests=specialization,
            subjects_handled=subjects,
            skills=skills,
            certifications=certifications,
            memberships=memberships,
            is_verified=(index % 4 != 0),
            is_demo=True,
        )
        db.session.add(profile)
        db.session.flush()

        degrees = [
            (undergraduate, "Undergraduate studies", previous, 2004 + index % 8),
            (postgraduate, specialization, "Anna University", 2007 + index % 8),
            ("Ph.D.", specialization, "IIT Madras", 2012 + index % 8),
        ]
        for degree, field, institution, year in degrees:
            db.session.add(Education(
                faculty_id=profile.id,
                degree=degree,
                specialization=field,
                institution=institution,
                graduation_year=year,
            ))

        first_years = max(1, round(years * 0.4, 1))
        db.session.add(TeachingExperience(
            faculty_id=profile.id,
            institution=previous,
            designation="Faculty member",
            subject=subjects.split(";")[0],
            years_of_experience=first_years,
            start_year=2026 - years,
            end_year=2026 - round(years * 0.6),
        ))
        db.session.add(TeachingExperience(
            faculty_id=profile.id,
            institution="FacultyHub Institute of Technology",
            designation=designation,
            subject=subjects.split(";")[-1].strip(),
            years_of_experience=round(years - first_years, 1),
            start_year=2026 - round(years * 0.6),
            end_year=None,
        ))
        db.session.add(Publication(
            faculty_id=profile.id,
            title=title,
            journal=journal,
            publication_year=2022 + index % 5,
            publication_type="Journal article",
        ))
        added += 1
    db.session.commit()
    for name in sorted({record[1] for record in FACULTY}):
        if not Department.query.filter_by(name=name).first():
            db.session.add(Department(name=name))
    db.session.commit()
    return added


if __name__ == "__main__":
    from backend.app import app, initialize_database

    with app.app_context():
        initialize_database()
        print("Added {} fictional demo faculty profiles.".format(seed_demo_data()))
        print("Demo faculty sign-in password: {}".format(DEMO_PASSWORD))
