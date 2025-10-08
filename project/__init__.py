import os
from flask import Flask, render_template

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

    # @app.errorhandler(404)
    # def not_found(e):
    #     return render_template("errors/404.html") if os.path.exists(os.path.join(tpl_dir, "errors/404.html")) else ("404 Not Found", 404)

    return app
