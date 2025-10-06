
from flask import jsonify, request, render_template

def wants_json():
    return request.path.startswith('/api') or 'application/json' in request.headers.get('Accept', '')

def register_error_handlers(app):
    @app.errorhandler(400)
    def bad_request(e):
        return (jsonify(error="bad_request", message=str(e)), 400) if wants_json() else (render_template('errors/400.html', message=str(e)), 400)
    @app.errorhandler(403)
    def forbidden(e):
        return (jsonify(error="forbidden"), 403) if wants_json() else (render_template('errors/403.html'), 403)
    @app.errorhandler(404)
    def not_found(e):
        return (jsonify(error="not_found"), 404) if wants_json() else (render_template('errors/404.html'), 404)
    @app.errorhandler(500)
    def server_error(e):
        return (jsonify(error="server_error"), 500) if wants_json() else (render_template('errors/500.html'), 500)
