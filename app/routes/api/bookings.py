
from flask import Blueprint, jsonify
bp = Blueprint('bookings_api', __name__)

@bp.get('/')
def placeholder():
    return jsonify({"message":"bookings API placeholder"})
