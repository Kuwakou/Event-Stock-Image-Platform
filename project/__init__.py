import os
from flask import Flask, session, g
from flask_mysqldb import MySQL
from flask_wtf.csrf import CSRFProtect
from flask_bootstrap import Bootstrap5

# Base paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR   = os.path.join(BASE_DIR, "static")

database = MySQL()
csrf = CSRFProtect()
bootstrap = Bootstrap5()

def _fetch_categories():
    cur = database.connection.cursor()
    cur.execute("SELECT * FROM categories ORDER BY name")
    categories = [row['name'] for row in cur.fetchall()]
    return categories

def create_app():
    app = Flask(
        __name__,
        template_folder=TEMPLATE_DIR,
        static_folder=STATIC_DIR,
    )
    
    app.config.update(
        SECRET_KEY="G5SECRETKEY",
        MYSQL_HOST="localhost",
        MYSQL_USER="root",
        MYSQL_PASSWORD="Mycomputer@123",
        MYSQL_DB="IFN582",
        MYSQL_CURSORCLASS="DictCursor",
        MAX_CONTENT_LENGTH=5 * 1024 * 1024,
        UPLOAD_FOLDER=os.path.join(STATIC_DIR, "uploads"),
        DEBUG_FAKE_USER_ID=4,
    )
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    database.init_app(app)
    csrf.init_app(app)
    
    @app.before_request
    def current_user():
        fake_id = app.config.get("DEBUG_FAKE_USER_ID")
        if fake_id is not None:
            session["user_id"] = int(fake_id)
            session["role"] = "vendor"
            g.current_user = {
                "id": session["user_id"],
                "role": session["role"]
            }

    @app.context_processor
    def inject_current_user():
        return {"current_user": getattr(g, "current_user", None)}
    
    @app.context_processor
    def inject_categories():
        return dict(categories=_fetch_categories())
    

    from .views import bp as main_bp
    app.register_blueprint(main_bp)
    from .vendor import bp as vendor_bp
    app.register_blueprint(vendor_bp, url_prefix="/vendor")

    return app



    '''
    #test for mysql
    @app.route('/test')
    def test_connection():
        try:
            cur = mysql.connection.cursor()
            cur.execute("SELECT VERSION()")
            version = cur.fetchone()
            cur.close()
            return f"Connected to MySQL, version: {version['VERSION()']}"
        except Exception as e:
            return f"Failed to connect to MySQL: {e}"
    '''