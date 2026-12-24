from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

import json
import os
import re
from functools import wraps

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from werkzeug.utils import secure_filename

from backend.resume_parser import extract_resume_text
from backend.skill_extractor import extract_skills


# ============================================================
# FLASK APPLICATION
# ============================================================

app = Flask(__name__)

# Secret key used for login sessions
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "local-development-secret-change-this"
)


# ============================================================
# FILE PATHS
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(
    BASE_DIR,
    "data"
)

RESUME_FOLDER = os.path.join(
    BASE_DIR,
    "resumes"
)

USERS_FILE = os.path.join(
    DATA_DIR,
    "users.json"
)

NOTIFICATIONS_FILE = os.path.join(
    DATA_DIR,
    "notifications.json"
)


# Create required folders if they don't exist
os.makedirs(
    DATA_DIR,
    exist_ok=True
)

os.makedirs(
    RESUME_FOLDER,
    exist_ok=True
)


# ============================================================
# RESUME UPLOAD SETTINGS
# ============================================================

ALLOWED_RESUME_EXTENSIONS = {
    "pdf",
    "docx"
}


# ============================================================
# JSON FILE FUNCTIONS
# ============================================================

def load_json(filename):
    if not os.path.exists(filename):
        return []

    try:
        with open(
            filename,
            "r",
            encoding="utf-8"
        ) as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return []


def save_json(filename, data):
    os.makedirs(
        os.path.dirname(filename),
        exist_ok=True
    )

    with open(
        filename,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            data,
            file,
            indent=4
        )


# ============================================================
# PASSWORD VALIDATION
# ============================================================

def valid_password(password):

    if len(password) < 8:
        return False

    if not re.search(r"[A-Z]", password):
        return False

    if not re.search(r"[a-z]", password):
        return False

    if not re.search(r"[0-9]", password):
        return False

    if not re.search(r"[^A-Za-z0-9]", password):
        return False

    return True


# ============================================================
# ROLE PROTECTION
# ============================================================

def login_required(role=None):

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            # User is not logged in
            if "user_id" not in session:

                flash(
                    "Please login first.",
                    "error"
                )

                return redirect(
                    url_for("login")
                )

            # User has wrong role
            if role and session.get("role") != role:

                flash(
                    "You do not have permission to access this page.",
                    "error"
                )

                return redirect(
                    url_for("home")
                )

            return function(
                *args,
                **kwargs
            )

        return wrapper

    return decorator


# ============================================================
# HOME
# ============================================================

@app.route("/")
def home():

    if "user_id" in session:

        role = session.get("role")

        if role == "admin":

            return redirect(
                url_for("admin_dashboard")
            )

        elif role == "recruiter":

            return redirect(
                url_for("recruiter_dashboard")
            )

        elif role == "applicant":

            return redirect(
                url_for("applicant_dashboard")
            )

    return redirect(
        url_for("login")
    )


# ============================================================
# LOGIN
# ============================================================

@app.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    if request.method == "POST":

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        password = request.form.get(
            "password",
            ""
        )

        selected_role = request.form.get(
            "role",
            ""
        ).strip().lower()


        # ----------------------------------------------------
        # Basic validation
        # ----------------------------------------------------

        if not email or not password or not selected_role:

            flash(
                "Please enter email, password and select a role.",
                "error"
            )

            return redirect(
                url_for("login")
            )


        # ----------------------------------------------------
        # Load users
        # ----------------------------------------------------

        users = load_json(
            USERS_FILE
        )


        # ----------------------------------------------------
        # Find account by email
        # ----------------------------------------------------

        user = None

        for existing_user in users:

            stored_email = str(
                existing_user.get(
                    "email",
                    ""
                )
            ).strip().lower()

            if stored_email == email:

                user = existing_user

                break


        # ----------------------------------------------------
        # Account does not exist
        # ----------------------------------------------------

        if user is None:

            flash(
                "No account found with this email.",
                "error"
            )

            return redirect(
                url_for("login")
            )


        # ----------------------------------------------------
        # Check role
        # ----------------------------------------------------

        stored_role = str(
            user.get(
                "role",
                ""
            )
        ).strip().lower()

        if stored_role != selected_role:

            flash(
                f"This account is registered as "
                f"{stored_role.title()}, "
                f"not {selected_role.title()}.",
                "error"
            )

            return redirect(
                url_for("login")
            )


        # ----------------------------------------------------
        # Check password
        # ----------------------------------------------------

        stored_password = user.get(
            "password",
            ""
        )

        try:

            password_correct = check_password_hash(
                stored_password,
                password
            )

        except Exception:

            password_correct = False


        if not password_correct:

            flash(
                "Incorrect password.",
                "error"
            )

            return redirect(
                url_for("login")
            )


        # ====================================================
        # LOGIN SUCCESS
        # ====================================================

        session.clear()

        session["user_id"] = user["id"]
        session["name"] = user["name"]
        session["email"] = user["email"]
        session["role"] = stored_role


        flash(
            "Login successful!",
            "success"
        )


        # ----------------------------------------------------
        # Redirect according to role
        # ----------------------------------------------------

        if stored_role == "admin":

            return redirect(
                url_for("admin_dashboard")
            )

        elif stored_role == "recruiter":

            return redirect(
                url_for("recruiter_dashboard")
            )

        elif stored_role == "applicant":

            return redirect(
                url_for("applicant_dashboard")
            )

        else:

            session.clear()

            flash(
                "Invalid account role.",
                "error"
            )

            return redirect(
                url_for("login")
            )


    return render_template(
        "login.html"
    )


# ============================================================
# REGISTRATION
# ============================================================

@app.route(
    "/register",
    methods=["GET", "POST"]
)
def register():

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        password = request.form.get(
            "password",
            ""
        )

        confirm_password = request.form.get(
            "confirm_password",
            ""
        )

        role = request.form.get(
            "role",
            ""
        ).strip().lower()


        # ----------------------------------------------------
        # Admin cannot register normally
        # ----------------------------------------------------

        if role not in [
            "applicant",
            "recruiter"
        ]:

            flash(
                "Invalid registration role.",
                "error"
            )

            return redirect(
                url_for("register")
            )


        # ----------------------------------------------------
        # Required fields
        # ----------------------------------------------------

        if not name or not email:

            flash(
                "Please fill in all required fields.",
                "error"
            )

            return redirect(
                url_for("register")
            )


        # ----------------------------------------------------
        # Password confirmation
        # ----------------------------------------------------

        if password != confirm_password:

            flash(
                "Passwords do not match.",
                "error"
            )

            return redirect(
                url_for("register")
            )


        # ----------------------------------------------------
        # Password strength
        # ----------------------------------------------------

        if not valid_password(password):

            flash(
                "Password must contain at least 8 characters, "
                "uppercase, lowercase, number and special character.",
                "error"
            )

            return redirect(
                url_for("register")
            )


        # ----------------------------------------------------
        # Load existing users
        # ----------------------------------------------------

        users = load_json(
            USERS_FILE
        )


        # ----------------------------------------------------
        # Check duplicate email
        # ----------------------------------------------------

        for user in users:

            existing_email = str(
                user.get(
                    "email",
                    ""
                )
            ).strip().lower()

            if existing_email == email:

                flash(
                    "An account with this email already exists.",
                    "error"
                )

                return redirect(
                    url_for("register")
                )


        # ----------------------------------------------------
        # Generate new user ID
        # ----------------------------------------------------

        if users:

            existing_ids = []

            for user in users:

                try:

                    existing_ids.append(
                        int(
                            user.get(
                                "id",
                                0
                            )
                        )
                    )

                except (ValueError, TypeError):

                    pass


            new_id = (
                max(existing_ids) + 1
                if existing_ids
                else 1
            )

        else:

            new_id = 1


        # ----------------------------------------------------
        # Create user
        # ----------------------------------------------------

        new_user = {

            "id": new_id,

            "name": name,

            "email": email,

            "password": generate_password_hash(
                password
            ),

            "role": role
        }


        users.append(
            new_user
        )


        # ----------------------------------------------------
        # Save user
        # ----------------------------------------------------

        save_json(
            USERS_FILE,
            users
        )


        flash(
            "Registration successful. Please login.",
            "success"
        )


        return redirect(
            url_for("login")
        )


    return render_template(
        "register.html"
    )


# ============================================================
# APPLICANT DASHBOARD
# ============================================================

@app.route(
    "/applicant/dashboard"
)
@login_required("applicant")
def applicant_dashboard():

    return render_template(
        "applicant_dashboard.html",

        name=session.get(
            "name"
        ),

        resume_filename=session.get(
            "resume_filename"
        ),

        extracted_skills=session.get(
            "extracted_skills",
            []
        )
    )


# ============================================================
# APPLICANT RESUME UPLOAD
# ============================================================

@app.route(
    "/applicant/upload-resume",
    methods=["POST"]
)
@login_required("applicant")
def upload_resume():

    # --------------------------------------------------------
    # Check file exists
    # --------------------------------------------------------

    if "resume" not in request.files:

        flash(
            "Please select a resume file.",
            "error"
        )

        return redirect(
            url_for("applicant_dashboard")
        )


    # THIS IS THE IMPORTANT FIX:
    # Get the uploaded file from request.files.
    file = request.files["resume"]


    # --------------------------------------------------------
    # Check filename
    # --------------------------------------------------------

    if file.filename == "":

        flash(
            "Please select a resume file.",
            "error"
        )

        return redirect(
            url_for("applicant_dashboard")
        )


    # --------------------------------------------------------
    # Check extension
    # --------------------------------------------------------

    original_filename = file.filename

    extension = os.path.splitext(
        original_filename
    )[1].lower().replace(
        ".",
        ""
    )


    if extension not in ALLOWED_RESUME_EXTENSIONS:

        flash(
            "Only PDF and DOCX resume files are allowed.",
            "error"
        )

        return redirect(
            url_for("applicant_dashboard")
        )


    # --------------------------------------------------------
    # Secure filename
    # --------------------------------------------------------

    safe_filename = secure_filename(
        original_filename
    )


    # --------------------------------------------------------
    # Applicant ID
    # --------------------------------------------------------

    applicant_id = session.get(
        "user_id"
    )


    # --------------------------------------------------------
    # Prevent filename conflicts
    # --------------------------------------------------------

    filename = (
        f"applicant_{applicant_id}_"
        f"{safe_filename}"
    )


    file_path = os.path.join(
        RESUME_FOLDER,
        filename
    )


    # --------------------------------------------------------
    # Save resume
    # --------------------------------------------------------

    try:

        file.save(
            file_path
        )

    except Exception as error:

        print(
            "Resume upload error:",
            error
        )

        flash(
            "There was a problem uploading your resume.",
            "error"
        )

        return redirect(
            url_for("applicant_dashboard")
        )


    # ========================================================
    # EXTRACT RESUME TEXT
    # ========================================================

    try:

        resume_text = extract_resume_text(
            file_path
        )

    except Exception as error:

        print(
            "Resume parsing error:",
            error
        )

        flash(
            "Resume was uploaded, but its text could not be extracted.",
            "error"
        )

        return redirect(
            url_for("applicant_dashboard")
        )


    # --------------------------------------------------------
    # Check extracted text
    # --------------------------------------------------------

    if not resume_text:

        flash(
            "Resume uploaded, but no readable text was found.",
            "error"
        )

        return redirect(
            url_for("applicant_dashboard")
        )


    # ========================================================
    # EXTRACT SKILLS
    # ========================================================

    try:

        extracted_skills = extract_skills(
            resume_text
        )

    except Exception as error:

        print(
            "Skill extraction error:",
            error
        )

        flash(
            "Resume was uploaded and parsed, but skills could not be extracted.",
            "error"
        )

        return redirect(
            url_for("applicant_dashboard")
        )


    # ========================================================
    # SAVE RESULTS TEMPORARILY IN SESSION
    # ========================================================

    session["resume_filename"] = filename

    session["resume_text"] = resume_text

    session["extracted_skills"] = extracted_skills


    # ========================================================
    # SUCCESS
    # ========================================================

    flash(
        "Resume uploaded and analyzed successfully!",
        "success"
    )


    return redirect(
        url_for("applicant_dashboard")
    )


# ============================================================
# RECRUITER DASHBOARD
# ============================================================

@app.route(
    "/recruiter/dashboard"
)
@login_required("recruiter")
def recruiter_dashboard():

    return render_template(
        "recruiter_dashboard.html",

        name=session.get(
            "name"
        )
    )


# ============================================================
# ADMIN DASHBOARD
# ============================================================

@app.route(
    "/admin/dashboard"
)
@login_required("admin")
def admin_dashboard():

    users = load_json(
        USERS_FILE
    )

    notifications = load_json(
        NOTIFICATIONS_FILE
    )


    applicants = [

        user

        for user in users

        if str(
            user.get(
                "role",
                ""
            )
        ).lower() == "applicant"

    ]


    recruiters = [

        user

        for user in users

        if str(
            user.get(
                "role",
                ""
            )
        ).lower() == "recruiter"

    ]


    return render_template(
        "admin_dashboard.html",

        name=session.get(
            "name"
        ),

        applicant_count=len(
            applicants
        ),

        recruiter_count=len(
            recruiters
        ),

        notification_count=len(
            notifications
        )
    )


# ============================================================
# LOGOUT
# ============================================================

@app.route(
    "/logout"
)
def logout():

    session.clear()

    flash(
        "You have been logged out.",
        "success"
    )

    return redirect(
        url_for("login")
    )


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=os.environ.get("FLASK_DEBUG") == "1"
    )