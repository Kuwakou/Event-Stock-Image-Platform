from flask import Blueprint, render_template
from project import database

bp = Blueprint('main', __name__)
vendorBp = Blueprint('vendor', __name__)

@bp.route('/')
def index():
    cursor = database.connection.cursor()
    cursor.execute('SELECT * FROM categories')
    categories = cursor.fetchall()
    cursor.close()
    return render_template('index.html', categories=categories)

@vendorBp.route('/gallery')
def gallery():
    return render_template('vendor_gallery.html')

@vendorBp.route('/management')
def management():
    return render_template('vendor_management.html')