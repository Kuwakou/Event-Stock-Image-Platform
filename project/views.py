from flask import Blueprint, render_template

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