from flask import Blueprint, render_template, abort
from project import database
from project.models import Image
import MySQLdb.cursors
bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/item_details/<int:id>')
def item_detail(id):
    cursor = database.connection.cursor(MySQLdb.cursors.DictCursor)  # ✅ Fix here
    cursor.execute('SELECT * FROM images WHERE id = %s', (id,))
    row = cursor.fetchone()
    cursor.close()

    if row is None:
        abort(404, description="Image not found")

    image = Image(
        id=row['id'],
        title=row['title'],
        description=row['description'],
        resolution=row['resolution'],
        format=row['format'],
        file_name=f"{row['id']}.{row['format']}" if row['format'] else None,
        uploaded_at=row['uploaded_at'],
        price=row['price'],
        event_id=row['event_id'],
        uploader_id=row['uploader_id'],
        url=row['url'],
        featured_in=row.get('featured_in') or [],
        tags=row.get('tags') or []
    )

    return render_template('item_details.html', item=image)
