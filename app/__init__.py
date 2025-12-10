from flask import Flask, render_template, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
import os

from dotenv import load_dotenv
from flask_login import LoginManager

load_dotenv()
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = "grades.login"

def create_app(config_name: str = os.environ.get("FLASK_CONFIG", "dev")) -> Flask:
    app = Flask(__name__)
    from .config import config_map
    app.config.from_object(config_map[config_name])
    print(f"Running in config: {config_name}")

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    with app.app_context():
        from .grades import grades_bp
        app.register_blueprint(grades_bp, url_prefix="/grades")

        # user loader: avoid circular import at module level
        from .models import User
        @login_manager.user_loader
        def load_user(user_id):
            return User.query.get(int(user_id))

        from app.grades.models import Grade

        if config_name == "test":
            print("Registered routes:")
            for rule in app.url_map.iter_rules():
                print(rule)

    @app.errorhandler(404)
    def not_found(e):
        return render_template('404.html'), 404
	
    @app.route('/')
    def index():
        return redirect(url_for('grades.index'))

    return app