import os
from flask import Flask, render_template
from flask_mysqldb import MySQL

# Initialize MySQL
database = MySQL()

# Base paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")

def create_app():
    app = Flask(
        __name__,
        template_folder=TEMPLATE_DIR,
        static_folder=STATIC_DIR,
    )

    # ✅ Database configuration
    app.config['MYSQL_HOST'] = 'localhost'
    app.config['MYSQL_USER'] = 'root'
    app.config['MYSQL_PASSWORD'] = 'Mycomputer@123'   # change to your MySQL password
    app.config['MYSQL_DB'] = 'ifn582'                 # change to your DB name
    app.config['MYSQL_CURSORCLASS'] = 'DictCursor'    # ✅ returns dict rows

    # Initialize the database
    database.init_app(app)

    # Default route
    @app.route("/")
    def index():
        return render_template("index.html")

    # Register other routes from views.py
    from .views import bp as main_bp
    app.register_blueprint(main_bp, url_prefix="")

    return app
