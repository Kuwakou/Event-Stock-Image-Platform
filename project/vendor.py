from flask import Blueprint, render_template

bp = Blueprint('vendor', __name__)

@bp.route('/gallery')
def gallery():
    return render_template('vendor_gallery.html')

@bp.route('/management')
def management():
    return render_template('vendor_management.html')