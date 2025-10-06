
from flask import Blueprint, jsonify
from ...db import get_dict_cursor

bp = Blueprint('categories_api', __name__)

@bp.get('/')
def list_categories():
    cur = get_dict_cursor()
    try:
        cur.execute("SELECT id, name FROM categories ORDER BY name")
        rows = cur.fetchall()
    finally:
        cur.close()
    return jsonify(categories=rows)
