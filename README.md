# Library Management System

A Flask web app for running a small library. Members browse and borrow books; librarians manage the catalogue and the members. I built it to practise the full path from database to rendered page: schema design, authentication, role-based access, and server-side validation.

![Books page](docs/books.png)
![Librarian users page](docs/users.png)
![All loans page](docs/loans.png)
![Inventory check](docs/check.png)

## Features

**Members**
- Register, log in, and log out
- Browse and search books by title or author
- Borrow a book and return it
- Dashboard with current loans, and a loan history page filterable by active or returned

**Librarians**
- Add, edit, and delete books
- Search members and activate or deactivate their accounts
- View all loans, searchable by member name or book title
- Dashboard with totals for books, members, and active loans
- Inventory check page that flags any book whose available copies don't match its total minus active loans

**Rules enforced on the server** (not just hidden in the UI)
- A book can only be borrowed if copies are available
- A member can't borrow the same book twice at once
- A member can have at most 3 active loans
- A book can't be deleted if it has any loan history
- Total copies can't be set below the number currently on loan
- The librarian account can't be deactivated

## Security

- Passwords are hashed with Werkzeug; plain passwords are never stored
- Role-based access through custom decorators: the wrong role gets a 403, and logged-out users are redirected to log in
- Deactivated users can't log in, and an existing session is dropped on the next request
- CSRF protection (Flask-WTF) on every POST form
- Secrets (`SECRET_KEY`, admin credentials) come from environment variables, not the code

## Tech stack

Python, Flask, Flask-SQLAlchemy, SQLite, Flask-Login, Flask-WTF, python-dotenv, Jinja2, Bootstrap 5 (CSS only, loaded from a CDN)

## Project structure

```
app.py          App factory, config, blueprint registration
models.py       User, Book, Loan models
auth.py         Register, login, logout
main.py         Books list, loans list, dashboard (shared by both roles)
member.py       Borrow and return (member only)
librarian.py    Book management, user management, inventory check (librarian only)
access.py       Role decorators and the search helper
extension.py    LoginManager instance
seed.py         Sample books and the first librarian account
templates/      Jinja templates (templates/librarian/ for librarian pages)
```

## Data model

- `users`: id, name, email (unique), password_hash, role (`member` or `librarian`), active
- `books`: id, title, author, total_copies, available_copies
- `loans`: id, user_id, book_id, borrowed_on, returned_on (NULL while the loan is active)

`available_copies` is stored on the book so availability checks are cheap. It should always equal `total_copies` minus the number of active loans, and the librarian's check page verifies exactly that.

## Setup

1. Clone the repo and create a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS / Linux
   ```
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in the values:
   ```
   SECRET_KEY=<a long random string>
   ADMIN_EMAIL=<email for the librarian login>
   ADMIN_PASSWORD=<password for the librarian login>
   ```
   Generate a key with:
   ```
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
4. Run the app:
   ```
   python app.py
   ```
5. Open http://127.0.0.1:5000/

On first run the app creates the SQLite database (in `instance/`), adds two sample books, and creates the librarian account from `ADMIN_EMAIL` and `ADMIN_PASSWORD`. New registrations always get the member role. If the two admin variables aren't set, no librarian is created.

## Routes

| Method | Path | Access | Purpose |
|---|---|---|---|
| GET | `/` | public | Default route, redirect to dashboard for logged in users, and login page to new/logged out users |
| GET, POST | `/register` | public | Create a member account |
| GET, POST | `/login` | public | Log in |
| POST | `/logout` | logged in | Log out |
| GET | `/dashboard` | logged in | Role-specific summary |
| GET | `/books` | logged in | List and search books |
| GET | `/loans` | logged in | Loan history (own loans for members, all for librarians) |
| POST | `/books/<id>/loan` | member | Borrow a book |
| POST | `/loans/<id>/return` | member | Return a book |
| GET, POST | `/books/new` | librarian | Add a book |
| GET, POST | `/books/<id>/edit` | librarian | Edit a book |
| POST | `/books/<id>/delete` | librarian | Delete a book |
| GET | `/users` | librarian | List and search members |
| POST | `/users/<id>/approval` | librarian | Activate or deactivate a member |
| GET | `/check` | librarian | Inventory consistency check |

## Known limitations

- No due dates, fines, or overdue tracking; a loan only records when a book was borrowed and returned
- Search matches the start of the title, author, or name only, and `%` and `_` typed by the user aren't escaped
- Borrowing updates `available_copies` with a read-then-write, which isn't atomic, so two simultaneous requests could take the last copy
- No pagination on the book, loan, or user lists
- No password reset, email verification, or login rate limiting
- SQLite and the Flask development server are fine for a demo, not for production use
- No automated tests yet
- No custom JavaScript; every action is a full page request

## Possible next steps

- Add tests for the loan rules and the role checks
- Make borrowing atomic with a conditional `UPDATE` or a row lock
- Add due dates and an overdue view
- Add live search with `fetch()` and a JSON endpoint
- Move to PostgreSQL and a production server for deployment