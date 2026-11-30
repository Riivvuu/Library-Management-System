from flask import Flask, render_template, request, flash, redirect, url_for
from models import db, Book

app = Flask(__name__)
app.config["SECRET_KEY"] = "sumthin"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///lms.db"

db.init_app(app)

with app.app_context():
    db.create_all()
    existing = db.session.query(Book).first()
    if not existing:
        book_1 = Book(
            title="1984", author="George Orwell", total_copies=5, available_copies=5
        )
        book_2 = Book(
            title="Berserk", author="Kentaro Miura", total_copies=6, available_copies=6
        )
        db.session.add_all([book_1, book_2])
        db.session.commit()


def search_conditions(q, *columns):
    conditions = []
    for col in columns:
        conditions.append(col.ilike(f"{q}%"))
    return conditions


@app.route("/books")
def books():
    q = request.args.get("q", "").strip()
    if q:
        conditions = search_conditions(q, Book.title, Book.author)
        query = Book.query.filter(db.or_(*conditions))
        list_books = query.all()
        return render_template("books.html", books=list_books, q=q)
    list_books = db.session.query(Book).all()
    return render_template("books.html", books=list_books)


@app.route("/books/new", methods=["GET", "POST"])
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
def book_delete(book_id):  # todo: block delete if the book has active loans
    this_book = db.get_or_404(Book, book_id)
    db.session.delete(this_book)
    db.session.commit()
    flash("Book deleted.", "success")
    return redirect(url_for("books"))


if __name__ == "__main__":
    app.run(debug=True)
