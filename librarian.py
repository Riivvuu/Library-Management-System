from flask import Blueprint, render_template, request, flash, redirect, url_for
from models import db, Book, User, Loan
from access import librarian_required, search_conditions

lb_bp = Blueprint("librarian", __name__)


@lb_bp.route("/users/<int:user_id>/approval", methods=["POST"])
@librarian_required
def approval(user_id):
    user = db.get_or_404(User, user_id)
    if user.role == "librarian":
        flash("The librarian account cannot be deactivated.", "danger")
    else:
        if user.active:
            user.active = False
            db.session.commit()
            flash(f"{user.name} is de-activated", "info")
        else:
            user.active = True
            db.session.commit()
            flash(f"{user.name} is activated", "info")
    return redirect(url_for("librarian.users"))


@lb_bp.route("/books/new", methods=["GET", "POST"])
@librarian_required
def new_book():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        tot_copies_raw = request.form.get("total_copies")

        try:
            tot_copies = int(tot_copies_raw)
        except (ValueError, TypeError):
            flash("Please enter a valid number", "danger")
            return render_template(
                "librarian/book_form.html", title=title, author=author
            )

        if not title or not author:
            flash("Please enter all required details", "danger")
            return render_template(
                "librarian/book_form.html",
                title=title,
                author=author,
                total_copies=tot_copies,
            )
        if len(title) > 100 or len(author) > 30:
            flash("You sure about the title or author name?", "danger")
            return render_template(
                "librarian/book_form.html",
                title=title,
                author=author,
                total_copies=tot_copies,
            )
        if tot_copies < 1:
            flash("Total copies cannot be less than 1", "danger")
            return render_template(
                "librarian/book_form.html",
                title=title,
                author=author,
                total_copies=tot_copies,
            )
        avl_copies = tot_copies
        n_book = Book(
            title=title,
            author=author,
            total_copies=tot_copies,
            available_copies=avl_copies,
        )
        db.session.add(n_book)
        db.session.commit()
        flash("New book added", "success")
        return redirect(url_for("main.books"))

    return render_template("librarian/book_form.html")


@lb_bp.route("/books/<int:book_id>/edit", methods=["GET", "POST"])
@librarian_required
def book_edit(book_id):
    this_book = db.get_or_404(Book, book_id)
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        tot_copies_raw = request.form.get("total_copies")
        try:
            tot_copies = int(tot_copies_raw)
        except (ValueError, TypeError):
            flash("Please enter a valid number", "danger")
            return render_template(
                "librarian/book_edit.html", title=title, author=author
            )

        if not title or not author:
            flash("Please enter all required details", "danger")
            return render_template(
                "librarian/book_edit.html",
                title=title,
                author=author,
                total_copies=tot_copies,
            )
        if len(title) > 100 or len(author) > 30:
            flash("You sure about the title or author name?", "danger")
            return render_template(
                "librarian/book_edit.html",
                title=title,
                author=author,
                total_copies=tot_copies,
            )
        loaned = this_book.total_copies - this_book.available_copies
        if tot_copies < 1:
            flash("Total copies cannot be less than 1", "danger")
            return render_template(
                "librarian/book_edit.html",
                title=title,
                author=author,
                total_copies=tot_copies,
            )
        if tot_copies < loaned:
            flash("Total copies cannot be lower than loaned copies", "danger")
            return render_template(
                "librarian/book_edit.html",
                title=title,
                author=author,
                total_copies=tot_copies,
            )

        this_book.title = title
        this_book.author = author
        this_book.total_copies = tot_copies
        this_book.available_copies = this_book.total_copies - loaned
        db.session.commit()
        flash("Book updated successfully.", "success")
        return redirect(url_for("main.books"))

    return render_template(
        "librarian/book_edit.html",
        title=this_book.title,
        author=this_book.author,
        total_copies=this_book.total_copies,
    )


@lb_bp.route("/books/<int:book_id>/delete", methods=["POST"])
@librarian_required
def book_delete(book_id):
    this_book = db.get_or_404(Book, book_id)
    if db.session.query(Loan).filter_by(book_id=this_book.id).first():
        flash("Book has a loan history, can't be deleted", "danger")
        return redirect(url_for("main.books"))
    db.session.delete(this_book)
    db.session.commit()
    flash("Book deleted.", "success")
    return redirect(url_for("main.books"))


@lb_bp.route("/users")
@librarian_required
def users():
    q = request.args.get("q", "").strip()
    if q:
        conditions = search_conditions(q, User.name, User.email)
        query = User.query.filter(db.or_(*conditions))
        list_users = query.all()
        return render_template("librarian/users.html", users=list_users, q=q)
    list_users = db.session.query(User).all()
    return render_template("librarian/users.html", users=list_users)


@lb_bp.route("/check")
@librarian_required
def check():
    problems = []
    for book in Book.query.all():
        active = (
            db.session.query(Loan).filter_by(book_id=book.id, returned_on=None).count()
        )
        expected = book.total_copies - active
        if expected != book.available_copies:
            problems.append(
                f"{book.title}: total {book.total_copies}, active loans {active}, available {book.available_copies} (expected {expected})"
            )

    return render_template("librarian/check.html", problems=problems)
