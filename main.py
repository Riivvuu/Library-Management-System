from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import (
    login_required,
    current_user,
)
from models import db, Book, User, Loan
from access import search_conditions

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return redirect(url_for("main.dashboard"))


@main_bp.route("/books")
@login_required
def books():
    q = request.args.get("q", "").strip()
    held_ids = set()
    if current_user.role == "member":
        held_ids = {l.book_id for l in current_user.loans if l.returned_on is None}  # noqa: E741
    query = Book.query
    if q:
        conditions = search_conditions(q, Book.title, Book.author)
        query = Book.query.filter(db.or_(*conditions))
    list_books = query.all()
    return render_template("books.html", books=list_books, q=q, held_ids=held_ids)


@main_bp.route("/loans")
@login_required
def loans():
    q = request.args.get("q", "").strip()
    status = request.args.get("status", "")
    is_librarian = current_user.role == "librarian"

    query = Loan.query.join(User).join(Book)
    if not is_librarian:
        query = query.filter(Loan.user_id == current_user.id)

    if q:
        columns = [User.name, Book.title] if is_librarian else [Book.title]
        query = query.filter(db.or_(*search_conditions(q, *columns)))
    if status == "active":
        query = query.filter(Loan.returned_on.is_(None))
    elif status == "returned":
        query = query.filter(Loan.returned_on.is_not(None))

    list_loans = query.order_by(Loan.borrowed_on.desc()).all()
    return render_template("loans.html", loans=list_loans, q=q, status=status)


@main_bp.route("/dashboard")
@login_required
def dashboard():
    if current_user.role == "librarian":
        return render_template(
            "dashboard.html",
            book_count=Book.query.count(),
            user_count=User.query.filter_by(role="member").count(),
            active_loan_count=Loan.query.filter(Loan.returned_on.is_(None)).count(),
        )
    if current_user.role == "member":
        return render_template(
            "dashboard.html",
            active_loan_count=Loan.query.filter(
                Loan.user_id == current_user.id,
                Loan.returned_on.is_(None),
            ).count(),
            loans=Loan.query.filter(
                Loan.user_id == current_user.id, Loan.returned_on.is_(None)
            ).all(),
        )
