from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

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


@app.route("/books")
def books():
    return render_template("books.html", books=list_books)


if __name__ == "__main__":
    app.run(debug=True)
