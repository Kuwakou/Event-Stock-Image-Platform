
from flask import Blueprint, jsonify
bp = Blueprint('orders_api', __name__)

@bp.get('/')
def placeholder():
    return jsonify({"message":"orders API placeholder"})
