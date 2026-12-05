import time
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User
auth_bp = Blueprint("auth", __name__)

# Simple in-memory login attempt tracker: {ip: [failed_count, first_attempt_timestamp]}
LOGIN_ATTEMPTS = {}
MAX_ATTEMPTS = 5
LOCKOUT_SECONDS = 300  # 5 minutes


def is_rate_limited(ip: str) -> bool:
    record = LOGIN_ATTEMPTS.get(ip)
    if not record:
        return False
    count, first_time = record
    if time.time() - first_time > LOCKOUT_SECONDS:
        LOGIN_ATTEMPTS.pop(ip, None)
        return False
    return count >= MAX_ATTEMPTS


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        # Password strength validation
        if len(password) < 8 or not any(c.isdigit() for c in password):
            flash("Password must be at least 8 characters long and include at least one number.", "danger")
            return redirect(url_for("auth.register"))

        if User.query.filter((User.username == username) | (User.email == email)).first():
            flash("Username or email is already registered.", "danger")
            return redirect(url_for("auth.register"))

        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash("Account created! Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":
        client_ip = request.remote_addr or "unknown"
        if is_rate_limited(client_ip):
            flash("Too many failed login attempts. Please wait 5 minutes before trying again.", "danger")
            return redirect(url_for("auth.login"))

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()

        # Generic error message prevents email enumeration
        if not user or not user.check_password(password):
            count, first_time = LOGIN_ATTEMPTS.get(client_ip, (0, time.time()))
            LOGIN_ATTEMPTS[client_ip] = (count + 1, first_time)
            flash("Invalid email or password.", "danger")
            return redirect(url_for("auth.login"))

        LOGIN_ATTEMPTS.pop(client_ip, None)
        login_user(user)
        return redirect(url_for("dashboard.index"))

    return render_template("auth/login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))