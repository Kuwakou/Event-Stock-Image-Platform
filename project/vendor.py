# project/vendor.py
import os, uuid, datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, session, abort
from werkzeug.utils import secure_filename
from project import database
from .forms import VendorUploadFormDB

bp = Blueprint('vendor', __name__, url_prefix='/vendor')
ALLOWED = {'jpg','jpeg','png','webp','gif'}

def _current_user_id():
    uid = session.get('user_id')
    if not uid:
        abort(403)
    return uid

def _save_to_uploads(fs) -> str:
    fn = secure_filename(fs.filename or '')
    if '.' not in fn: raise ValueError('Invalid filename')
    ext = fn.rsplit('.', 1)[1].lower()
    if ext not in ALLOWED: raise ValueError('Unsupported file type')
    new_name = f"{uuid.uuid4().hex}.{ext}"
    folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(folder, exist_ok=True)
    fs.save(os.path.join(folder, new_name))
    return new_name

@bp.route('/management', methods=['GET', 'POST'])
def management():
    form = VendorUploadFormDB()
    cur = database.connection.cursor()
    try:
        cur.execute("SELECT id, name FROM events ORDER BY name")
        events = cur.fetchall()
        form.event_id.choices = [(e['id'], e['name']) for e in events] if events else [(1, 'General')]
    except Exception:
        form.event_id.choices = [(1, 'General')]

    uid = _current_user_id()

    if form.validate_on_submit():
        try:
            filename_only = _save_to_uploads(form.image.data)
        except Exception as e:
            flash(str(e), 'danger')
            return redirect(url_for('vendor.management'))

        uploaded_at = datetime.date.today()
        price_val = float(form.price.data) if form.price.data is not None else 0.0

        cur.execute(
            """INSERT INTO images
               (title, description, resolution, format, uploaded_at, price, event_id, uploader_id, url)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (
                form.title.data.strip(),
                form.description.data or "",
                form.resolution.data,
                form.fmt.data,
                uploaded_at,
                price_val,
                form.event_id.data,
                uid,
                filename_only
            )
        )
        database.connection.commit()
        flash("Image uploaded!", "success")
        return redirect(url_for('vendor.management'))

    cur.execute(
        "SELECT * FROM images WHERE uploader_id=%s ORDER BY uploaded_at DESC, id DESC",
        (uid,)
    )
    images = cur.fetchall()
    cur.close()

    return render_template('vendor_management.html', form=form, images=images)

@bp.get('/gallery')
def my_gallery():
    uid = session.get('user_id') or abort(403)
    return redirect(url_for('vendor.gallery', vendor_id=int(uid)))

@bp.get('/gallery/<int:vendor_id>')
def gallery(vendor_id):
    cur = database.connection.cursor()

    try:
        cur.execute("SELECT id, name FROM users WHERE id=%s AND role='vendor'", (vendor_id,))
        vendor = cur.fetchone()
    except Exception:
        vendor = None
    if not vendor:
        vendor = {"id": vendor_id, "name": f"Vendor #{vendor_id}"}

    where_sql = "WHERE i.uploader_id=%s"
    params = [vendor_id]

    cur.execute(f"""
        SELECT
            i.id, i.title, i.price, i.url, i.uploaded_at, i.resolution, i.format,
            e.name AS event_name,
            GROUP_CONCAT(DISTINCT c.name ORDER BY c.name SEPARATOR '||') AS categories_csv
        FROM images i
        LEFT JOIN events e          ON e.id = i.event_id
        LEFT JOIN image_category ic ON ic.image_id = i.id
        LEFT JOIN categories c      ON c.id = ic.category_id
        {where_sql}
        GROUP BY i.id, i.title, i.price, i.url, i.uploaded_at, i.resolution, i.format, e.name
        ORDER BY i.uploaded_at DESC, i.id DESC
    """, params)

    images = cur.fetchall()
    cur.close()

    for row in images:
        row['categories'] = (row.get('categories_csv') or '').split('||') if row.get('categories_csv') else []

    total = len(images)

    return render_template(
        'vendor_gallery.html',
        vendor=vendor,
        images=images,
        vendor_id=vendor_id,
        total=total,
    )
