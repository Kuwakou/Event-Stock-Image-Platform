from flask import Blueprint, render_template, abort
from project.models import Image
from project import database

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    cursor = database.connection.cursor()
    cursor.execute('SELECT * FROM categories')
    categories = cursor.fetchall()
    cursor.close()
    return render_template('index.html', categories=categories)

@bp.route("/item/<int:id>")
def item_detail(id):
    # ✅ Use DictCursor globally (already set in app config)
    cursor = database.connection.cursor()
    cursor.execute("SELECT * FROM images WHERE id = %s", (id,))
    row = cursor.fetchone()
    cursor.close()

    if row is None:
        abort(404, description="Image not found")

    # 🟡 Dynamically build the filename using ID + format
    file_name = f"{row['id']}.{row['format']}"

    # ✅ Map DB row to Image object
    image = Image(
       id=row['id'],
    title=row['title'],
    description=row['description'],
    resolution=row['resolution'],
    format=row['format'],
    file_name=file_name,
    uploaded_at=row['uploaded_at'],
    price=row.get('price') or 0.0,
    views=row.get('views') or 0,
    downloads=row.get('downloads') or 0,
    event_id=row['event_id'],
    uploader_id=row['uploader_id'],
    # Add default lists for featured_in, tags if needed
    featured_in=row.get('featured_in') or [],
    tags=row.get('tags') or []
    )

    return render_template("item_details.html", item=image)
