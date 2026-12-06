from datetime import date
from flask import Blueprint, redirect, flash, url_for, abort
from flask_login import current_user
from models import db, Book, Loan
from access import member_required

mb_bp = Blueprint("member", __name__)


@mb_bp.route("/books/<int:book_id>/loan", methods=["POST"])
@member_required
def loan(book_id):
    book = db.get_or_404(Book, book_id)

    if book.available_copies <= 0:
        flash("No more copies available, please wait a few days", "danger")
        return redirect(url_for("main.books"))
    if (
        db.session.query(Loan)
        .filter_by(user_id=current_user.id, book_id=book.id, returned_on=None)
        .first()
    ):
        flash("You've already loaned this book", "danger")
        return redirect(url_for("main.books"))
    if (
        db.session.query(Loan)
        .filter_by(user_id=current_user.id, returned_on=None)
        .count()
        >= 3
    ):
        flash("You can't loan more than 3 books at once", "danger")
        return redirect(url_for("main.books"))
    n_loan = Loan(user_id=current_user.id, book_id=book.id)
    book.available_copies -= 1
    db.session.add(n_loan)
    db.session.commit()
    flash("Successfully loaned", "success")
    return redirect(url_for("main.books"))


@mb_bp.route("/loans/<int:loan_id>/return", methods=["POST"])
@member_required
def loan_return(loan_id):
    this_loan = db.get_or_404(Loan, loan_id)
    if this_loan.user_id != current_user.id:
        abort(404)
    if this_loan.returned_on:
        flash("You have already returned this book", "info")
        return redirect(url_for("main.loans"))
    this_loan.returned_on = date.today()
    this_book = this_loan.book
    this_book.available_copies += 1
    db.session.commit()
    flash("Successfully returned", "success")
    return redirect(url_for("main.loans"))
