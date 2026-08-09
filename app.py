from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)


# =========================================================
# HOME / LOGIN
# =========================================================

@app.route("/")
def home():
    return render_template("login.html")


# =========================================================
# LOGIN
# =========================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email")
        password = request.form.get("password")

        # Temporary login logic.
        # We will connect this to the database later.
        if email and password:
            return redirect(url_for("dashboard"))

        return render_template(
            "login.html",
            error="Please enter your email and password."
        )

    return render_template("login.html")


# =========================================================
# DASHBOARD
# =========================================================

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# =========================================================
# CREATE JOB
# =========================================================

@app.route("/create-job")
def create_job():
    return render_template("create_job.html")


# =========================================================
# RESUME UPLOAD
# =========================================================

@app.route("/upload-resume")
def upload_resume():
    return render_template("upload_resume.html")


# =========================================================
# CANDIDATE
# =========================================================

@app.route("/candidate")
def candidate():
    return render_template("candidate.html")


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":
    app.run(debug=True)
    