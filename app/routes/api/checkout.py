
from flask import Blueprint, jsonify
bp = Blueprint('checkout_api', __name__)

@bp.get('/')
def placeholder():
    return jsonify({"message":"checkout API placeholder"})
