import os
from flask import Flask
from flask_wtf import CSRFProtect
from dotenv import load_dotenv


from models import db, User

from extension import login_manager
from seed import seed

load_dotenv()
csrf = CSRFProtect()


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///lms.db"
    csrf.init_app(app)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    with app.app_context():
        db.create_all()
        seed()

    from auth import auth_bp
    from librarian import lb_bp
    from main import main_bp
    from member import mb_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(lb_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(mb_bp)

    return app


@login_manager.user_loader
def load_user(user_id):
    user = db.session.get(User, int(user_id))
    if user is None or not user.active:
        return None
    return user


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
