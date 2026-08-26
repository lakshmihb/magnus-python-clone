from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate
from config import config

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()
migrate = Migrate()


def create_app(config_name='default'):
    app = Flask(__name__,
                template_folder='templates',
                static_folder='../static')

    app.config.from_object(config[config_name])

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    migrate.init_app(app, db)

    # Login manager settings
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'

    # Register blueprints
    from app.auth import auth_bp
    app.register_blueprint(auth_bp)

    from app.employees import employees_bp
    app.register_blueprint(employees_bp, url_prefix='/employees')

    from app.tasks import tasks_bp
    app.register_blueprint(tasks_bp, url_prefix='/tasks')

    from app.departments import departments_bp
    app.register_blueprint(departments_bp, url_prefix='/departments')

    from app.reports import reports_bp
    app.register_blueprint(reports_bp, url_prefix='/reports')

    from app.main import main_bp
    app.register_blueprint(main_bp)

    return app
