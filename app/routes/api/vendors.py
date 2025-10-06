
from flask import Blueprint, jsonify
from ...db import get_dict_cursor

bp = Blueprint('vendors_api', __name__)

@bp.get('/')
def list_vendors():
    cur = get_dict_cursor()
    try:
        cur.execute("SELECT id, name FROM vendors ORDER BY name")
        rows = cur.fetchall()
    finally:
        cur.close()
    return jsonify(vendors=rows)

@bp.get('/<int:vendor_id>/items')
def vendor_items(vendor_id):
    cur = get_dict_cursor()
    try:
        cur.execute("SELECT * FROM items WHERE vendor_id=%s ORDER BY created_at DESC", (vendor_id,))
        rows = cur.fetchall()
    finally:
        cur.close()
    return jsonify(items=rows)
