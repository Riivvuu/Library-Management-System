from flask import Flask, render_template, request, flash, redirect, url_for

app = Flask(__name__)
app.secret_key = "sumthin"

list_books = [
    {
        "id": 1,
        "title": "1984",
        "author": "George Orwell",
        "total_copies": 5,
        "available_copies": 5,
    },
    {
        "id": 2,
        "title": "Berserk",
        "author": "Kentaro Miura",
        "total_copies": 4,
        "available_copies": 4,
    },
    {
        "id": 3,
        "title": "The Great Gatsby",
        "author": "F. Scott Fitzgerald",
        "total_copies": 5,
        "available_copies": 5,
    },
]
next_id = 4


def increment():
    global next_id  # Tells Python to use the global 'count'
    next_id += 1


@app.route("/books")
def books():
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

        if tot_copies < 1:
            flash("Total copies cannot be less than 1", "danger")
            return render_template(
                "book_form.html", title=title, author=author, total_copies=tot_copies
            )
        avl_copies = tot_copies
        n_book = {
            "id": next_id,
            "title": title,
            "author": author,
            "total_copies": tot_copies,
            "available_copies": avl_copies,
        }
        list_books.append(n_book)
        increment()
        flash("New book added", "success")
        return redirect(url_for("books"))

    return render_template("book_form.html")


if __name__ == "__main__":
    app.run()
