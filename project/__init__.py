import os
from flask import Flask
from flask_bootstrap import Bootstrap5
from flask_mysqldb import MySQL

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR   = os.path.join(BASE_DIR, "static")

database = MySQL()

def create_app():
    app = Flask(
        __name__,
        template_folder=TEMPLATE_DIR,
        static_folder=STATIC_DIR,
    )
    
    app.debug = True
    app.secret_key = 'BetterSecretNeeded123'
    app.config['MYSQL_USER'] = 'root'
    app.config['MYSQL_PASSWORD'] = 'adminpassword'
    app.config['MYSQL_DB'] = 'IFN582'
    app.config['MYSQL_HOST'] = 'localhost'
    app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

    database.init_app(app)
    bootstrap = Bootstrap5(app)
    
    from .views import bp as main_bp
    app.register_blueprint(main_bp)
    from .views import vendorBp as vendor_bp
    app.register_blueprint(vendor_bp, url_prefix="/vendor")

    return app
