from flask import Blueprint, render_template
from project import database

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    cursor = database.connection.cursor()
    cursor.execute('SELECT * FROM categories')
    categories = cursor.fetchall()
    cursor.close()
    return render_template('index.html', categories=categories)