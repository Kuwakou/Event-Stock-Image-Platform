import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from hashlib import sha256
from .forms import LoginForm, RegisterForm, AddItemForm
from functools import wraps
from project import database
from project.db import check_for_user, add_user, is_admin, get_all_products, get_product, is_vendor, is_customer, get_user_role, get_vendor_products
from datetime import datetime
from werkzeug.utils import secure_filename

from flask import Blueprint, render_template, abort
from project.models import Image
from project import database

import MySQLdb.cursors
bp = Blueprint('main', __name__)
# Configuration for file uploads
UPLOAD_FOLDER = 'project/static/img'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


def login_required(f):
    """Require user to be logged in"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session or not session['logged_in']:
            flash('Please login first', 'warning')
            return redirect(url_for('main.login'))
        return f(*args, **kwargs)
    return decorated_function


def role_required(*roles):
    """Require user to have specific role(s)"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'logged_in' not in session or not session['logged_in']:
                flash('Please login first', 'warning')
                return redirect(url_for('main.login'))

            user_role = session.get('user', {}).get('role')
            if user_role not in roles:
                flash('You do not have permission to access this page', 'error')
                return redirect(url_for('main.index'))

            return f(*args, **kwargs)
        return decorated_function
    return decorator


def save_image(image_file):
    if image_file and allowed_file(image_file.filename):
        filename = secure_filename(image_file.filename)
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        image_file.save(filepath)
        return filename
    return None


def allowed_file(filename):
    ALLOWED_EXTENSIONS = set(['ips'])
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@bp.route('/')
def index():
    user = None
    if 'logged_in' in session and session['logged_in']:
        cursor = database.connection.cursor()
        cursor.execute("SELECT * FROM users WHERE user_id = %s",
                       (session['user']['user_id'],))
        user = cursor.fetchone()
        cursor.close()
    products = get_all_products()
    return render_template('index.html', user=user)

    cur = database.connection.cursor()
    cur.execute("""
        SELECT
            i.id,
            i.title,
            i.price,
            i.url,
            i.resolution,
            i.uploaded_at,
            i.uploader_id,
            COALESCE(
                NULLIF(CONCAT_WS(' ',
                    NULLIF(u.firstname, ''),
                    NULLIF(u.surname,  '')
                ), ''),
                CONCAT('Vendor #', i.uploader_id)
            ) AS vendor_name,
            e.name AS event_name,
            GROUP_CONCAT(DISTINCT c.name ORDER BY c.name SEPARATOR '||') AS categories_csv
        FROM images i
        LEFT JOIN users          u  ON u.id = i.uploader_id
        LEFT JOIN events         e  ON e.id = i.event_id
        LEFT JOIN image_category ic ON ic.image_id = i.id
        LEFT JOIN categories     c  ON c.id = ic.category_id
        GROUP BY
            i.id, i.title, i.price, i.url, i.resolution, i.uploaded_at,
            i.uploader_id, u.firstname, u.surname, e.name
        ORDER BY i.uploaded_at DESC, i.id DESC
    """)

    items = cur.fetchall()
    cur.close()

    for row in items:
        csv = row.get('categories_csv')
        row['categories'] = csv.split('||') if csv else []

    return render_template('index.html', items=items)

@bp.route('/item_details/<int:id>')
def item_detail(id):
    cursor = database.connection.cursor(MySQLdb.cursors.DictCursor)

    #JOIN images → events → image_category → categories tables in db to get all details
    cursor.execute('''
        SELECT 
            images.id,
            images.title,
            images.description,
            images.resolution,
            images.format,
            images.uploaded_at,
            images.price,
            images.event_id,
            images.uploader_id,
            images.url,
            images.views,
            images.downloads,
            events.location, --  gets details of image location
            events.name AS event_name,
            GROUP_CONCAT(categories.name) AS categories  --  gets details of image tags
        FROM images
        LEFT JOIN events ON images.event_id = events.id
        LEFT JOIN image_category ON images.id = image_category.image_id
        LEFT JOIN categories ON image_category.category_id = categories.id
        WHERE images.id = %s
        GROUP BY images.id
    ''', (id,))

    row = cursor.fetchone()
    cursor.close()

    if row is None:
        abort(404, description="Image not found")

    # Map DB row to Image dataclass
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
        views=row['views'],
        downloads=row['downloads'],
        location=row['location'],
        tags=row['categories'].split(',') if row['categories'] else []  # ✅ categories as list
    )

    return render_template('item_details.html', item=image)


@bp.route('/register/', methods=['POST', 'GET'])
def register():
    form = RegisterForm()
    if request.method == 'POST':
        print(1)
        print(form.validate_on_submit())
        if form.validate_on_submit():
            form.password.data = sha256(
                form.password.data.encode()).hexdigest()
            # Check if the user already exists
            user = check_for_user(form.username.data, form.password.data)
            print(user)
            if user:
                flash('User already exists', 'error')
                return redirect(url_for('main.register'))

            print(2)
            add_user(form)
            print(3)

            flash('Registration successful!')
            return redirect(url_for('main.login'))

    return render_template('index.html', form=form)


@bp.route('/login/', methods=['POST', 'GET'])
def login():
    form = LoginForm()

    if request.method == 'POST':
        if form.validate_on_submit():
            form.password.data = sha256(
                form.password.data.encode()).hexdigest()
            user, role = check_for_user(form.username.data, form.password.data)
            if not user:

                flash('Invalid username or password', 'error')
                return redirect(url_for('main.login'))

            # Store full user info in session
            session['user'] = {
                'user_id': user.info.id,
                'firstname': user.info.firstname,
                'surname': user.info.surname,
                'email': user.info.email,
                'role': role,
                'is_admin': role == 'admin',
                'is_vendor': role == 'vendor',
                'is_customer': role == 'customer'
            }
            session['logged_in'] = True
            flash('Login successful!')

            if role == 'admin':
                return redirect(url_for('main.vendor_management'))
            elif role == 'vendor':
                return redirect(url_for('main.vendor_management'))
            else:
                return redirect(url_for('main.index'))

    return render_template('index.html', form=form)


@bp.route('/logout/')
def logout():
    session.pop('user', None)
    session.pop('logged_in', None)
    flash('You have been logged out.')
    return redirect(url_for('main.index'))

# Admin route


@bp.route('/admin/')
@role_required('admin')
# @only_admins
def admin():
    # check if the user is logged in and is an admin
    if 'user' not in session or session['user']['user_id'] == 0:
        flash('Please log in before managing orders.', 'error')
        return redirect(url_for('main.login'))
    if not session['user']['is_admin']:
        flash('You do not have permission to manage orders.', 'error')
        return redirect(url_for('main.index'))
    # create the forms
    itemform = AddItemForm()

    return render_template('vendor_management.html', itemform=itemform)


@bp.route('/admin/vendor customer/<int:user_id>/delete', methods=['POST'])
@role_required('admin')
def delete_user(user_id):
    cursor = database.connection.cursor()
    cursor.execute("SELECT * FROM users WHERE user_id = %s", (user_id,))
    users = cursor.fetchone()

    cursor.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
    database.connection.commit()
    flash('User deleted successfully', 'success')

    cursor.close()
    return redirect(url_for('main.vendor_management'))

# vendor route


@bp.route('/vendor/management', methods=['GET', 'POST'])
@role_required('vendor', 'admin')
def vendor_management():
    """Unified page for vendor and admin to manage products"""
    from .forms import AddItemForm
    form = AddItemForm()

    # Handle product upload (POST request from the form on same page)
    if form.validate_on_submit():
        # Handle image upload
        image_filename = None
        if form.item_image.data:
            image_filename = save_image(form.item_image.data)

        cursor = database.connection.cursor()
        cursor.execute("""
            INSERT INTO products (name, description, price, stock, image, tags,
                                location, camera, license, vendor_id, created_at, is_active)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            form.item_title.data,
            form.item_description.data,
            float(form.item_price.data),
            form.item_stock.data,
            image_filename,
            form.item_tags.data,
            form.item_location.data,
            form.item_camera.data,
            form.item_license.data,
            session['user']['user_id'],
            datetime.now(),
            True
        ))
        database.connection.commit()
        cursor.close()
        flash('Product added successfully!', 'success')
        return redirect(url_for('main.vendor_management'))

    # Get products based on role
    user_id = session['user']['user_id']
    user_role = session['user']['role']

    if user_role == 'admin':
        # Admin sees all products
        cursor = database.connection.cursor()
        cursor.execute("""
            SELECT proudct.*, users.username as vendor_name
            FROM products product
            JOIN users users ON products.vendor_id = users.user_id
            ORDER BY products.created_at DESC
        """)
        products = cursor.fetchall()
        cursor.close()
    else:
        # Vendor sees only their products
        products = get_vendor_products(user_id)

    return render_template('vendor_management.html', form=form, products=products)
