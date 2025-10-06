# app/__init__.py
import os
from flask import Flask, render_template

def create_app():
    here = os.path.dirname(__file__)
    tpl_dir = os.path.join(here, "templates")
    app = Flask(__name__, template_folder=tpl_dir)
    app.secret_key = "dev"  # flash 용

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html") if os.path.exists(os.path.join(tpl_dir, "errors/404.html")) else ("404 Not Found", 404)

    return app
