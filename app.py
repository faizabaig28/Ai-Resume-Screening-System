from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

import os
import re
from functools import wraps
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

# Import our SQLite database functions
from backend.database import get_db_connection, init_database


# ============================================================
# FLASK APPLICATION
# ============================================================

app = Flask(__name__)

# Secret key used for login sessions
app.secret_key = "change-this-secret-key-later"


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

# Make sure the database and tables exist
init_database()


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
                    "You do not have permission "
                    "to access this page.",
                    "error"
                )

                return redirect(
                    url_for("home")
                )

            return function(*args, **kwargs)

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

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        # ----------------------------------------------------
        # Get form data
        # ----------------------------------------------------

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
        # Find user in SQLite
        # ----------------------------------------------------

        connection = get_db_connection()

        user = connection.execute(
            """
            SELECT *
            FROM users
            WHERE LOWER(email) = LOWER(?)
            """,
            (email,)
        ).fetchone()

        connection.close()


        # ----------------------------------------------------
        # Account doesn't exist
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
            user["role"]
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

        stored_password = user["password"]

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

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        # ----------------------------------------------------
        # Get form data
        # ----------------------------------------------------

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
        # Only Applicant and Recruiter can register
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
        # Password requirements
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
        # Hash password
        # ----------------------------------------------------

        hashed_password = generate_password_hash(
            password
        )


        # ----------------------------------------------------
        # Insert user into SQLite
        # ----------------------------------------------------

        connection = get_db_connection()

        try:

            connection.execute(
                """
                INSERT INTO users
                (
                    name,
                    email,
                    password,
                    role
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    name,
                    email,
                    hashed_password,
                    role
                )
            )

            connection.commit()

        except Exception as error:

            connection.close()

            # Most likely duplicate email
            if "UNIQUE constraint failed" in str(error):

                flash(
                    "An account with this email already exists.",
                    "error"
                )

            else:

                print(
                    "Registration database error:",
                    error
                )

                flash(
                    "Unable to create account. Please try again.",
                    "error"
                )

            return redirect(
                url_for("register")
            )

        connection.close()


        # ----------------------------------------------------
        # Registration successful
        # ----------------------------------------------------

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

@app.route("/applicant/dashboard")
@login_required("applicant")
def applicant_dashboard():

    return render_template(
        "applicant_dashboard.html",
        name=session.get("name")
    )


# ============================================================
# RECRUITER DASHBOARD
# ============================================================

@app.route("/recruiter/dashboard")
@login_required("recruiter")
def recruiter_dashboard():

    return render_template(
        "recruiter_dashboard.html",
        name=session.get("name")
    )


# ============================================================
# ADMIN DASHBOARD
# ============================================================

@app.route("/admin/dashboard")
@login_required("admin")
def admin_dashboard():

    connection = get_db_connection()


    # --------------------------------------------------------
    # Count applicants
    # --------------------------------------------------------

    applicant_count = connection.execute(
        """
        SELECT COUNT(*)
        FROM users
        WHERE role = 'applicant'
        """
    ).fetchone()[0]


    # --------------------------------------------------------
    # Count recruiters
    # --------------------------------------------------------

    recruiter_count = connection.execute(
        """
        SELECT COUNT(*)
        FROM users
        WHERE role = 'recruiter'
        """
    ).fetchone()[0]


    # --------------------------------------------------------
    # Count notifications
    # --------------------------------------------------------

    notification_count = connection.execute(
        """
        SELECT COUNT(*)
        FROM notifications
        """
    ).fetchone()[0]


    connection.close()


    return render_template(
        "admin_dashboard.html",

        name=session.get("name"),

        applicant_count=applicant_count,

        recruiter_count=recruiter_count,

        notification_count=notification_count
    )


# ============================================================
# LOGOUT
# ============================================================

@app.route("/logout")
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
        debug=True
    )