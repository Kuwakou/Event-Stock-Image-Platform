
from flask import Blueprint, jsonify
bp = Blueprint('cart_api', __name__)

@bp.get('/')
def placeholder():
    return jsonify({"message":"cart API placeholder"})
