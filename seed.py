import os
from werkzeug.security import generate_password_hash
from models import db, Book, User


def seed():
    if not db.session.query(Book).first():
        book_1 = Book(
            title="1984", author="George Orwell", total_copies=5, available_copies=5
        )
        book_2 = Book(
            title="Berserk", author="Kentaro Miura", total_copies=6, available_copies=6
        )
        db.session.add_all([book_1, book_2])
        db.session.commit()

    if not db.session.query(User).filter_by(role="librarian").first():
        adm_name = "Rivu"
        adm_email = os.environ.get("ADMIN_EMAIL")
        adm_password = os.environ.get("ADMIN_PASSWORD")
        if not adm_email or not adm_password:
            print("No ADMIN_EMAIL/ADMIN_PASSWORD set; no librarian created")
            return
        admin = User(
            name=adm_name,
            email=adm_email,
            password_hash=generate_password_hash(adm_password),
            role="librarian",
            active=True,
        )
        db.session.add(admin)
        db.session.commit()
