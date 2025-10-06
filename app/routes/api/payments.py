
from flask import Blueprint, jsonify
bp = Blueprint('payments_api', __name__)

@bp.get('/')
def placeholder():
    return jsonify({"message":"payments API placeholder"})
