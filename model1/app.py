"""
app.py
Flask web application for the Emergency Ambulance Routing System.
Routes implement the use case diagram; models/ holds one class per
diagram entity (User, Driver, Operator, HospitalStaff, Administrator,
Ambulance, Hospital, EmergencyRequest).
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash

from models.db import init_db, get_connection
from models.user import User
from models.drivers import Driver
from models.operator import Operator
from models.hospital_staff import HospitalStaff
from models.administrator import Administrator
from models.ambulance import Ambulance
from models.hospital import Hospital
from models.emergency_request import EmergencyRequest

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-in-production"


def current_user():
    """Rehydrate the logged-in user object from the session each request."""
    user_id = session.get("user_id")
    if user_id is None:
        return None
    return User.get_by_id(user_id)


def require_role(user, role):
    return user is not None and user.role == role


# --------------------------------------------------------------------------
# Auth (Login / Logout use case)
# --------------------------------------------------------------------------
@app.route("/", methods=["GET"])
def index():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def login():
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "").strip()
    user = User.login(email, password)
    if user is None:
        flash("Invalid email or password.", "error")
        return redirect(url_for("index"))
    session["user_id"] = user.user_id
    return redirect(url_for("dashboard"))


@app.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect(url_for("index"))


@app.route("/dashboard")
def dashboard():
    user = current_user()
    if user is None:
        return redirect(url_for("index"))

    if isinstance(user, Driver):
        ambulance, req = user.view_route()
        return render_template("driver_dashboard.html", user=user, ambulance=ambulance, request=req)

    elif isinstance(user, Operator):
        conn = get_connection()
        pending = conn.execute(
            "SELECT * FROM emergency_requests WHERE status = 'pending'"
        ).fetchall()
        conn.close()
        return render_template(
            "operator_dashboard.html",
            user=user,
            pending_requests=pending,
            available_ambulances=Ambulance.get_available(),
            fleet=Ambulance.get_all(),
            all_requests=EmergencyRequest.get_all(),
        )

    elif isinstance(user, HospitalStaff):
        return render_template("hospital_dashboard.html", user=user, hospitals=Hospital.get_all())

    elif isinstance(user, Administrator):
        return render_template("admin_dashboard.html", user=user, users=user.manage_users("list"))

    return redirect(url_for("index"))


# --------------------------------------------------------------------------
# Driver use cases
# --------------------------------------------------------------------------
@app.route("/driver/update-status", methods=["POST"])
def driver_update_status():
    user = current_user()
    if not require_role(user, "driver"):
        return redirect(url_for("index"))
    try:
        user.update_status(request.form.get("status"))
        flash("Status updated.", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("dashboard"))


# --------------------------------------------------------------------------
# Operator use cases
# --------------------------------------------------------------------------
@app.route("/operator/new-request", methods=["POST"])
def operator_new_request():
    user = current_user()
    if not require_role(user, "operator"):
        return redirect(url_for("index"))
    location = request.form.get("location", "").strip()
    emergency_type = request.form.get("emergency_type", "").strip()
    request_id = user.manage_emergency_request(location, emergency_type)
    flash(f"Emergency request #{request_id} logged.", "success")
    return redirect(url_for("dashboard"))


@app.route("/operator/assign", methods=["POST"])
def operator_assign():
    user = current_user()
    if not require_role(user, "operator"):
        return redirect(url_for("index"))
    request_id = request.form.get("request_id")
    ambulance_id = request.form.get("ambulance_id")
    if not request_id or not ambulance_id:
        flash("Select both a request and an ambulance.", "error")
        return redirect(url_for("dashboard"))
    ok, message = user.assign_ambulance(int(request_id), int(ambulance_id))
    flash(message, "success" if ok else "error")
    return redirect(url_for("dashboard"))


# --------------------------------------------------------------------------
# Hospital staff use cases
# --------------------------------------------------------------------------
@app.route("/hospital/update-capacity", methods=["POST"])
def hospital_update_capacity():
    user = current_user()
    if not require_role(user, "hospital_staff"):
        return redirect(url_for("index"))
    hospital_id = int(request.form.get("hospital_id"))
    beds = int(request.form.get("available_beds"))
    user.update_hospital_capacity(hospital_id, beds)
    flash("Hospital capacity updated.", "success")
    return redirect(url_for("dashboard"))


# --------------------------------------------------------------------------
# Administrator use cases
# --------------------------------------------------------------------------
@app.route("/admin/add-user", methods=["POST"])
def admin_add_user():
    user = current_user()
    if not require_role(user, "admin"):
        return redirect(url_for("index"))
    user.manage_users(
        "add",
        name=request.form.get("name", "").strip(),
        email=request.form.get("email", "").strip(),
        password=request.form.get("password", "").strip(),
        role=request.form.get("role"),
        license_no=request.form.get("license_no", "").strip() or None,
    )
    flash("User added.", "success")
    return redirect(url_for("dashboard"))


@app.route("/admin/remove-user", methods=["POST"])
def admin_remove_user():
    user = current_user()
    if not require_role(user, "admin"):
        return redirect(url_for("index"))
    user.manage_users("remove", user_id=int(request.form.get("user_id")))
    flash("User removed.", "success")
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    init_db(seed=True)
    app.run(debug=True, host="0.0.0.0", port=5000)
