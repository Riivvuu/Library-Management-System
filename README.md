# PRACTICE PROJECT: BOOK LENDING DESK
## Roles: 
- **Librarian** (created by seed script, no registration)
- **Members** (register).
## Tables:
- **users:** id, name, email (unique), password_hash, role, active
- **books:** id, title, author, copies_total, copies_available
- **loans:** id, user_id, book_id, borrowed_on, returned_on (empty until returned)

## Stages, each done when it works and I can explain it:
1. List and add books from a Python list, Bootstrap table and form (routes, GET/POST, Jinja inheritance, redirect after POST, flash).
2. Move to SQLite: add, edit, delete, search by title (models, create_all, session, queries, get_or_404). Data survives restart; deleting the .db rebuilds from code.
3. Register, login, logout, seeded librarian, role guard (hashing, Flask-Login, sessions, before_request). Member gets 403 on librarian URLs; deactivated member is cut off on next click.
4. Borrow a book (foreign keys, relationship, seat/copy accounting in one commit). Rules: no borrowing at 0 copies, no borrowing the same book twice while holding it, max 3 active loans per member.
5. Return a book, my history, librarian's all-loans page with filters (joins, filters, ilike). copies_available must always equal copies_total minus active loans.
6. Break it on purpose: negative copies, duplicate email, someone else's loan ID, missing fields all fail cleanly.

**Stretch:** due date 14 days after borrowing plus overdue list; librarian approval of new members; one invented rule needing a clash-style check.

**I am ready for bigger projects when I can, with no help:** 
1. Write a GET/POST route that validates and redirects.
2. Define two tables with a foreign key and relationship and query across them.
3. Keep a counter consistent through create/cancel/move.
4. Guard routes by role and cut off deactivated users. 
5. Read a traceback and name the cause. 
6. Rebuild stages 3 and 4 in an empty folder in one sitting.

## Notes to self

### Role based functionalities

1. **Librarian:** 
- sees the number of books, loans and members in dashboard. 
- They can further view details of each book, members, and loans. 
- They can add books, edit, or remove them from catalogue.
- They can also deactivate and re-activate each member.
- They can search each book and user by their title and name respectively, in the books and users dashboard.
- They can search loans from loans dashboard by applying various filters.

2. **Members:**
- see their current loans in dashboard. 
- They can return the book from dashboard. 
- They can see book details and whether they are available. 
- If available, they can loan the book.
- They can see their current and past loans in the loan history page

### Templates

Base is the default template, which has... lets say a header, and a footer, which stay visible for every url. all other html files extend base. index is the homepage, which asks user to login or register. then theres register and login files. for librarian, theres dashboard, books, book_details, book_form, members, and loans. for members, theres dashboard, books, book_details, and loan_history.

1. base.html
2. index.html
3. register.html
4. login.html
5. librarian\
- dashboard.html
- books.html
- book_details.html
- book_form.html
6. members\
- dashboard.html
- books.html
- book_details.html
- loan_history.html

## Notes by AI Assistant

| Stage | Written by you | Asked me about |
|---|---|---|
| 0 | Feature notes, template plan, id warm-up script | Stage 1 planning, id generation, validation approach, warm-up review |
| 1a | app.py (list, route), base.html, books.html; fixed name clash and typo after review (table now displays) | Bootstrap basics, how to apply classes |
| 1b | Form attempt in progress | How to break the form into steps, common error meanings |
| 1 | app.py (list, routes, add route with validation, increment()), base.html, books.html, book_form.html, flash loop | Bootstrap usage, form debugging in steps, where to call increment(), value="{{ }}" pre-fill. Fixes after review: name clash, typo, early return, except that didn't stop, GET-path crash. Explained to you: Post/Redirect/Get, session signing, why available is server-set |
| 2 | models.py, init_app, seed, add/edit/delete routes, search (prefix match, your choice), loaned formula (found on review, fixed and tested by you), q fix | App context, GET vs POST for delete, Book.id vs book.id, or_(*conditions). Explained to you: loaned trace, confirmation-page idea |
| 3 | Register, login, load_user inactive rule, logout, approval, role checks, template conditions | load_user explained three ways, Flask-Login setup, three zip reviews that found missing guards and the approval bugs. Asked me for the librarian_required decorator code; explained to you. You apply it to the routes |
| 4 | Loan model, borrow route, buttons, held_ids, delete rule | Cap and same-book bugs found in review, join approach explained |
|| Borrow route, held_ids, delete rule, /loans fixes you made yourself | Cleaner books.html and navbar provided on request; |
| 5 | Return route, dashboard, nav, /check logic, template cleanups | /loans route, form, check.html, books.html and navbar provided by me on request; you applied them. Old and new versions compared at your request |
