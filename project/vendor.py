import os, uuid, datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, session, abort
from werkzeug.utils import secure_filename
from project import database
from .forms import VendorUploadFormDB, VendorEditFormDB

bp = Blueprint('vendor', __name__, url_prefix='/vendor')
ALLOWED = {'jpg','jpeg','png','webp','gif'}

def _current_user_id():
    uid = session.get('user_id')
    if not uid:
        abort(403)
    return uid

def _save_to_uploads(fs) -> str:
    fn = secure_filename(fs.filename or '')
    if '.' not in fn:
        raise ValueError('Invalid filename')
    ext = fn.rsplit('.', 1)[1].lower()
    if ext not in ALLOWED:
        raise ValueError('Unsupported file type')
    new_name = f"{uuid.uuid4().hex}.{ext}"

    folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(folder, exist_ok=True)
    fs.save(os.path.join(folder, new_name))

    # 템플릿에선 url_for('static', filename=img.url) 로 렌더 → 'uploads/...' 만 저장
    return f"uploads/{new_name}"


def _get_image_or_403(image_id: int, owner_id: int):
    cur = database.connection.cursor()
    cur.execute("SELECT * FROM images WHERE id=%s", (image_id,))
    row = cur.fetchone()
    cur.close()
    if not row:
        abort(404)
    if int(row['uploader_id']) != int(owner_id):
        abort(403)
    return row


@bp.route('/edit/<int:image_id>', methods=['GET', 'POST'])
def edit(image_id):
    uid = _current_user_id()
    img = _get_image_or_403(image_id, uid)

    form = VendorEditFormDB()
    cur = database.connection.cursor()
    try:
        cur.execute("SELECT id, name FROM events ORDER BY name")
        evs = cur.fetchall()
        form.event_id.choices = [(e['id'], e['name']) for e in evs] if evs else [(1, 'General')]
    except Exception:
        form.event_id.choices = [(1, 'General')]

    if request.method == 'GET':
        form.title.data = img['title']
        form.description.data = img.get('description') or ''
        form.event_id.data = img['event_id']
        form.resolution.data = img['resolution']
        form.fmt.data = img['format']
        form.price.data = img.get('price')

    if form.validate_on_submit():
        new_url = img['url']
        if form.image.data:
            new_url = _save_to_uploads(form.image.data)
            if img['url'] and img['url'].startswith('uploads/'):
                old = os.path.join(current_app.config['UPLOAD_FOLDER'], os.path.basename(img['url']))
                if os.path.exists(old):
                    os.remove(old)

        cur.execute("""
            UPDATE images
               SET title=%s, description=%s, resolution=%s, format=%s,
                   price=%s, event_id=%s, url=%s
             WHERE id=%s
        """, (
            form.title.data.strip(),
            form.description.data or '',
            form.resolution.data,
            form.fmt.data,
            float(form.price.data) if form.price.data is not None else 0.0,
            form.event_id.data,
            new_url,
            image_id
        ))
        database.connection.commit()
        cur.close()
        flash('Item updated.', 'success')
        return redirect(url_for('vendor.management'))

    cur.close()
    return render_template('vendor_edit.html', form=form, image=img)

@bp.post('/delete/<int:image_id>')
def delete(image_id):
    uid = _current_user_id()
    img = _get_image_or_403(image_id, uid)

    if img['url'] and img['url'].startswith('uploads/'):
        path = os.path.join(current_app.config['UPLOAD_FOLDER'], os.path.basename(img['url']))
        if os.path.exists(path):
            os.remove(path)

    cur = database.connection.cursor()
    try:
        cur.execute("DELETE FROM image_category WHERE image_id=%s", (image_id,))
    except Exception:
        pass
    cur.execute("DELETE FROM images WHERE id=%s", (image_id,))
    database.connection.commit()
    cur.close()

    flash('Item deleted.', 'success')
    return redirect(url_for('vendor.management'))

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
