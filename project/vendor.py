import os
import uuid
import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, session, abort
from werkzeug.utils import secure_filename
from . import database
from .forms import VendorUploadFormDB, VendorEditFormDB
import re
from MySQLdb import IntegrityError

bp = Blueprint('vendor', __name__, url_prefix='/vendor')
ALLOWED = {'jpg', 'jpeg', 'png', 'webp', 'gif'}
UUID_RE = re.compile(r"^[0-9a-f]{32}\.[a-z0-9]+$") # UUID = unique random ID → no filename conflict, no guessable URLs.
UPLOAD_SUBDIR = "uploads"


def _is_user_upload(url: str) -> bool:
    return bool(url) and url.lstrip("/").startswith(f"{UPLOAD_SUBDIR}/")

def _abs_static_path(relpath: str) -> str:
    safe = (relpath or "").lstrip("/")
    return os.path.join(current_app.static_folder, safe)


def _delete_file_if_unreferenced(url: str) -> bool:
    if not _is_user_upload(url):
        return False

    cursor = database.connection.cursor()
    cursor.execute("SELECT COUNT(*) AS c FROM images WHERE url=%s", (url,))
    still = cursor.fetchone()["c"]
    cursor.close()
    if still > 0:
        return False

    path = _abs_static_path(url)
    uploads_root = os.path.join(current_app.static_folder, UPLOAD_SUBDIR)
    try:
        if os.path.commonpath([os.path.realpath(path), os.path.realpath(uploads_root)]) != os.path.realpath(uploads_root):
            return False
    except Exception:
        return False

    if os.path.exists(path):
        try:
            os.remove(path)
            return True
        except Exception:
            return False
    return False


def _remove_uploaded_file(url: str):
    if not url:
        return
    try:
        folder = current_app.config['UPLOAD_FOLDER']
        path = os.path.join(folder, os.path.basename(url))
        if os.path.commonpath([folder, os.path.abspath(path)]) != os.path.abspath(folder):
            return
        if os.path.exists(path):
            os.remove(path)
    except Exception as e:
        current_app.logger.warning(f"Failed to remove file {url}: {e}")


def _current_user_id():
    uid = session.get('user', {}).get('user_id')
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

    return f"uploads/{new_name}"


def _get_image(image_id: int, owner_id: int):
    cursor = database.connection.cursor()
    cursor.execute("SELECT * FROM images WHERE id=%s", (image_id,))
    row = cursor.fetchone()
    cursor.close()
    if not row:
        abort(404)
    if int(row['vendor_id']) != int(owner_id):
        abort(403)
    return row


@bp.route('/edit/<int:image_id>', methods=['GET', 'POST'])
def edit(image_id):
    uid = _current_user_id()
    img = _get_image(image_id, uid)

    form = VendorEditFormDB()
    cursor = database.connection.cursor()
    try:
        try:
            cursor.execute("SELECT id, name FROM events ORDER BY name")
            evs = cursor.fetchall()
            form.event_id.choices = [(e['id'], e['name'])
                                     for e in evs] if evs else [(1, 'General')]
        except Exception:
            form.event_id.choices = [(1, 'General')]

        if request.method == 'GET':
            form.title.data = img['title']
            form.description.data = img.get('description') or ''
            form.event_id.data = img['event_id']
            form.resolution.data = img['resolution']
            form.format.data = img['format']
            form.price.data = img.get('price')

        if form.validate_on_submit():
            new_url = img['url']
            if form.image.data:
                new_url = _save_to_uploads(form.image.data)
                _remove_uploaded_file(img['url'])

            try:
                cursor.execute("""
                    UPDATE images
                       SET title=%s,
                           description=%s,
                           resolution=%s,
                           format=%s,
                           price=%s,
                           event_id=%s,
                           url=%s
                     WHERE id=%s
                """, (
                    (form.title.data or '').strip(),
                    (form.description.data or '').strip() or None,
                    form.resolution.data,
                    form.format.data,
                    float(form.price.data) if form.price.data is not None else 0.0,
                    form.event_id.data,
                    new_url,
                    image_id
                ))
                database.connection.commit()
                flash('Image updated.', 'success')
                return redirect(url_for('vendor.management'))
            except IntegrityError:
                database.connection.rollback()
                flash(
                    'Save failed due to invalid data. Please check required fields.', 'danger')
            except Exception as e:
                database.connection.rollback()
                current_app.logger.exception(e)
                flash('Unexpected error while saving. Please try again.', 'danger')

        elif request.method == 'POST':
            for _, errs in form.errors.items():
                for msg in errs:
                    flash(msg, 'danger')

        return render_template('vendor_edit.html', form=form, image=img)

    finally:
        cursor.close()


@bp.post('/delete/<int:image_id>')
def delete(image_id):
    uid = _current_user_id()
    img = _get_image(image_id, uid)

    cursor = database.connection.cursor()
    cursor.execute("DELETE FROM images WHERE id=%s", (image_id,))
    database.connection.commit()
    cursor.close()

    _remove_uploaded_file(img['url'])
    flash('Image deleted.', 'success')
    return redirect(url_for('vendor.management'))


@bp.route('/management', methods=['GET', 'POST'])
def management():
    form = VendorUploadFormDB()
    cursor = database.connection.cursor()

    try:
        cursor.execute("SELECT id, name FROM events ORDER BY name")
        events = cursor.fetchall()
        form.event_id.choices = [(e['id'], e['name'])
                                 for e in events] if events else [(1, 'General')]
    except Exception:
        form.event_id.choices = [(1, 'General')]

    uid = _current_user_id()

    if request.method == 'POST':
        if not form.validate_on_submit():
            for _, errs in form.errors.items():
                for msg in errs:
                    flash(msg, 'danger')
        else:
            try:
                filename_only = _save_to_uploads(form.image.data)
            except Exception as e:
                flash(str(e), 'danger')
            else:
                uploaded_at = datetime.date.today()
                price = float(
                    form.price.data) if form.price.data is not None else 0.0
                cursor.execute(
                    """INSERT INTO images
                       (title, description, resolution, format, uploaded_at, price, event_id, vendor_id, url)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (
                        form.title.data.strip(),
                        form.description.data or "",
                        form.resolution.data,
                        form.format.data,
                        uploaded_at,
                        price,
                        form.event_id.data,
                        uid,
                        filename_only
                    )
                )
                database.connection.commit()
                cursor.close()
                flash("Image uploaded!", "success")
                return redirect(url_for('vendor.management'))

    cursor.execute(
        "SELECT * FROM images WHERE vendor_id=%s ORDER BY uploaded_at DESC, id DESC",
        (uid,)
    )
    images = cursor.fetchall()
    cursor.close()
    return render_template('vendor_management.html', form=form, images=images)

@bp.get('/gallery')
def my_gallery():
    uid = session.get('user', {}).get('user_id')
    if not uid:
        abort(403)
    return redirect(url_for('vendor.gallery', vendor_id=int(uid)))


@bp.get('/gallery/<int:vendor_id>')
def gallery(vendor_id):
    cursor = database.connection.cursor()

    try:
        cursor.execute(
            "SELECT id, firstname, surname FROM users WHERE id=%s AND role='vendor'", (vendor_id,))
        vendor_data = cursor.fetchone()
        vendor = {name: vendor_data['firstname'] + ' ' +
                  vendor_data['surname'] for name in ('id', 'name')}
    except Exception:
        vendor = None
    if not vendor:
        vendor = {"id": vendor_id, "name": f"Vendor #{vendor_id}"}

    where_sql = "WHERE i.vendor_id=%s"
    params = [vendor_id]

    cursor.execute(f"""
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

    images = cursor.fetchall()
    cursor.close()

    for row in images:
        row['categories'] = (row.get('categories_csv') or '').split(
            '||') if row.get('categories_csv') else []

    total = len(images)

    return render_template(
        'vendor_gallery.html',
        vendor=vendor,
        images=images,
        vendor_id=vendor_id,
        total=total,
    )
