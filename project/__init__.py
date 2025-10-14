# project/__init__.py
import os
from flask import Flask, render_template
from flask_mysqldb import MySQL
from flask_bootstrap import Bootstrap5
from jinja2 import TemplateNotFound

# Base paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")

# create extension without binding to an app yet
bootstrap = Bootstrap5()
database = None


def create_app():
    app = Flask(
        __name__,
        template_folder=TEMPLATE_DIR,
        static_folder=STATIC_DIR,
    )

    # config
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key')
    app.config['MYSQL_HOST'] = 'localhost'
    app.config['MYSQL_USER'] = 'roots'
    app.config['MYSQL_PASSWORD'] = ''
    app.config['MYSQL_DB'] = 'ifn582'
    app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

    database = MySQL(app)

    # initialize extensions
    bootstrap.init_app(app)

    # index route (keeps in __init__ for now as you had it)
    @app.get("/")
    def index():
        try:
            return render_template("index.html")
        except TemplateNotFound as e:
            # raise a clearer error (this will appear in the traceback)
            raise RuntimeError(
                f"Template not found: {e.name!r}. Looked in: {TEMPLATE_DIR}"
            ) from e

    # register blueprints (if any)
    from .views import bp as main_bp
    app.register_blueprint(main_bp, url_prefix="")

    return app
