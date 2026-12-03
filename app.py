from datetime import date
from flask import Flask, render_template, request, flash, redirect, url_for, abort
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user,
    LoginManager,
)
from models import db, Book, User, Loan
from sqlalchemy.exc import IntegrityError
from functools import wraps

login_manager = LoginManager()

app = Flask(__name__)
app.config["SECRET_KEY"] = "sumthin"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///lms.db"


db.init_app(app)
login_manager.init_app(app)
login_manager.login_view = "login"

with app.app_context():
    db.create_all()
    existing_book = db.session.query(Book).first()
    if not existing_book:
        book_1 = Book(
            title="1984", author="George Orwell", total_copies=5, available_copies=5
        )
        book_2 = Book(
            title="Berserk", author="Kentaro Miura", total_copies=6, available_copies=6
        )
        db.session.add_all([book_1, book_2])
        db.session.commit()

    existing_user = db.session.query(User).filter_by(role="librarian").first()
    if not existing_user:
        adm_name = "Rivu"
        adm_email = "adm@gmail.com"
        adm_password = "asdlkjferjgot45@"
        admin = User(
            name=adm_name,
            email=adm_email,
            password_hash=generate_password_hash(adm_password),
            role="librarian",
            active=True,
        )
        db.session.add(admin)
        db.session.commit()


@login_manager.user_loader
def load_user(user_id):
    user = db.session.get(User, int(user_id))
    if user is None or not user.active:
        return None
    return user


def search_conditions(q, *columns):
    conditions = []
    for col in columns:
        conditions.append(col.ilike(f"{q}%"))
    return conditions


def librarian_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated:
            return login_manager.unauthorized()
        if current_user.role != "librarian":
            abort(403)
        return f(*args, **kwargs)

    return wrapper


@app.route("/register", methods=["GET", "POST"])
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
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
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
        return redirect(url_for("dashboard"))
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Logged out", "success")
    return redirect(url_for("login"))


@app.route("/users/<int:user_id>/approval", methods=["POST"])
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
    return redirect(url_for("users"))


@app.route("/books")
@login_required
def books():
    q = request.args.get("q", "").strip()
    held_ids = set()
    if current_user.role == "member":
        held_ids = {l.book_id for l in current_user.loans if l.returned_on is None}
    query = Book.query
    if q:
        conditions = search_conditions(q, Book.title, Book.author)
        query = Book.query.filter(db.or_(*conditions))
    list_books = query.all()
    return render_template("books.html", books=list_books, q=q, held_ids=held_ids)


@app.route("/books/new", methods=["GET", "POST"])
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
            return render_template("book_form.html", title=title, author=author)

        if not title or not author:
            flash("Please enter all required details", "danger")
            return render_template(
                "book_form.html", title=title, author=author, total_copies=tot_copies
            )
        if len(title) > 100 or len(author) > 30:
            flash("You sure about the title or author name?", "danger")
            return render_template(
                "book_form.html", title=title, author=author, total_copies=tot_copies
            )
        if tot_copies < 1:
            flash("Total copies cannot be less than 1", "danger")
            return render_template(
                "book_form.html", title=title, author=author, total_copies=tot_copies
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
        return redirect(url_for("books"))

    return render_template("book_form.html")


@app.route("/books/<int:book_id>/edit", methods=["GET", "POST"])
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
            return render_template("book_edit.html", title=title, author=author)

        if not title or not author:
            flash("Please enter all required details", "danger")
            return render_template(
                "book_edit.html",
                title=title,
                author=author,
                total_copies=tot_copies,
            )
        if len(title) > 100 or len(author) > 30:
            flash("You sure about the title or author name?", "danger")
            return render_template(
                "book_edit.html",
                title=title,
                author=author,
                total_copies=tot_copies,
            )
        loaned = this_book.total_copies - this_book.available_copies
        if tot_copies < 1:
            flash("Total copies cannot be less than 1", "danger")
            return render_template(
                "book_edit.html",
                title=title,
                author=author,
                total_copies=tot_copies,
            )
        if tot_copies < loaned:
            flash("Total copies cannot be lower than loaned copies", "danger")
            return render_template(
                "book_edit.html",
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
        return redirect(url_for("books"))

    return render_template(
        "book_edit.html",
        title=this_book.title,
        author=this_book.author,
        total_copies=this_book.total_copies,
    )


@app.route("/books/<int:book_id>/delete", methods=["POST"])
@librarian_required
def book_delete(book_id):
    this_book = db.get_or_404(Book, book_id)
    if db.session.query(Loan).filter_by(book_id=this_book.id).first():
        flash("Book has a loan history, can't be deleted", "danger")
        return redirect(url_for("books"))
    db.session.delete(this_book)
    db.session.commit()
    flash("Book deleted.", "success")
    return redirect(url_for("books"))


@app.route("/users")
@librarian_required
def users():
    q = request.args.get("q", "").strip()
    if q:
        conditions = search_conditions(q, User.name, User.email)
        query = User.query.filter(db.or_(*conditions))
        list_users = query.all()
        return render_template("users.html", users=list_users, q=q)
    list_users = db.session.query(User).all()
    return render_template("users.html", users=list_users)


@app.route("/loans")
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


@app.route("/books/<int:book_id>/loan", methods=["POST"])
@login_required
def loan(book_id):
    if current_user.role != "member":
        abort(403)

    book = db.get_or_404(Book, book_id)

    if book.available_copies <= 0:
        flash("No more copies available, please wait a few days", "danger")
        return redirect(url_for("books"))
    if (
        db.session.query(Loan)
        .filter_by(user_id=current_user.id, book_id=book.id, returned_on=None)
        .first()
    ):
        flash("You've already loaned this book", "danger")
        return redirect(url_for("books"))
    if (
        db.session.query(Loan)
        .filter_by(user_id=current_user.id, returned_on=None)
        .count()
        >= 3
    ):
        flash("You can't loan more than 3 books at once", "danger")
        return redirect(url_for("books"))
    n_loan = Loan(user_id=current_user.id, book_id=book.id)
    book.available_copies -= 1
    db.session.add(n_loan)
    db.session.commit()
    flash("Successfully loaned", "success")
    return redirect(url_for("books"))


@app.route("/loans/<int:loan_id>/return", methods=["POST"])
@login_required
def loan_return(loan_id):
    if current_user.role == "librarian":
        abort(403)
    this_loan = db.get_or_404(Loan, loan_id)
    if this_loan.user_id != current_user.id:
        abort(404)
    if this_loan.returned_on:
        flash("You have already returned this book", "info")
        return redirect(url_for("loans"))
    this_loan.returned_on = date.today()
    this_book = this_loan.book
    this_book.available_copies += 1
    db.session.commit()
    flash("Successfully returned", "success")
    return redirect(url_for("loans"))


@app.route("/dashboard")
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


@app.route("/check")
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

    return render_template("check.html", problems=problems)


if __name__ == "__main__":
    app.run(debug=True)
