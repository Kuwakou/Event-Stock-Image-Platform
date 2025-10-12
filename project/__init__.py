import os
from flask import Flask, render_template

# Base paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR   = os.path.join(BASE_DIR, "static")

def create_app():
    app = Flask(
        __name__,
        template_folder=TEMPLATE_DIR,
        static_folder=STATIC_DIR,
    )

    @app.get("/")
    def index():
        return render_template("index.html")
    
    from .views import bp as main_bp
    app.register_blueprint(main_bp)
    from .vendor import bp as vendor_bp
    app.register_blueprint(vendor_bp, url_prefix="/vendor")

    return app
