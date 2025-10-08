from flask import Blueprint, render_template, request, session, flash
# from miltontours.db import get_tours, get_orders, get_order
# from miltontours.db import get_cities, get_city, get_tours_for_city

# from miltontours.forms import CheckoutForm

bp = Blueprint('main', __name__)


@bp.route('/')
def index():
    return render_template('index.html')


@bp.route("/item/<int:id>")
def item_detail(id):
    item = {
        "title": "Sunset Photo",
        "image": "sunset.jpg",
        "author": "Ankush Kumar",
        "price": 19.99,
        "views": 120,
        "downloads": 45,
        "tags": ["nature", "sunset", "photography"],
        "featured_in": ["Gallery A", "Summer Collection"],
        "location": "QUT Gardens Point Campus, Brisbane QLD, Australia",
        "published": "2 weeks ago",
        "camera": "Nikon, D5600",
        "license": "Free to use under the Unsplash License"
    }

    # 👇 make sure the filename matches your template file
    return render_template("item_details.html", item=item)