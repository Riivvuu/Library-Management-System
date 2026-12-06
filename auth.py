from flask import Blueprint, render_template, request, flash, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import (
    login_user,
    logout_user,
    login_required,
)
from models import db, User
from sqlalchemy.exc import IntegrityError


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or not password:
            flash("Enter all details", "danger")
            return render_template("register.html", name=name, email=email)
        if len(name) > 30:
            flash("That name can't be real, too large", "danger")
            return render_template("register.html", name=name, email=email)
        if len(password) < 6:
            flash("Password too short", "danger")
            return render_template("register.html", name=name, email=email)
        password_hash = generate_password_hash(password)
        new_user = User(
            name=name,
            email=email,
            password_hash=password_hash,
            role="member",
            active=True,
        )
        db.session.add(new_user)
        try:
            db.session.commit()
        except IntegrityError:
            flash("That email is already registered", "danger")
            db.session.rollback()
            return render_template("register.html", name=name, email=email)
        flash("Registered successfully, please proceed to login", "success")
        return redirect(url_for("auth.login"))
    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if not email or not password:
            flash("Enter all details", "danger")
            return render_template("login.html", email=email, password=password)
        if user is None or not check_password_hash(user.password_hash, password):
            flash("Invalid password or email", "danger")
            return render_template("login.html")
        if not user.active:
            flash("You have been deactivated, contact librarian", "danger")
            return render_template("login.html")
        login_user(user)
        flash("Logged in", "success")
        return redirect(url_for("main.dashboard"))
    return render_template("login.html")


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Logged out", "success")
    return redirect(url_for("auth.login"))
