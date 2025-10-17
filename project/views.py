from flask import Blueprint, render_template, request, session, flash, redirect, url_for, abort
from project.models import Image
import os
from hashlib import sha256
from .forms import LoginForm, RegisterForm, AddItemForm, CheckoutForm
from functools import wraps
from project import database
from project.db import check_for_user, add_user, check_username_exists, get_user_role
from datetime import datetime
from werkzeug.utils import secure_filename
import MySQLdb.cursors

bp = Blueprint('main', __name__)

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
            return redirect(url_for('main.index'))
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
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS



@bp.route('/')
def index():
    #Get current user if logged in
    user = None
    if 'logged_in' in session and session['logged_in']:
        cursor = database.connection.cursor()
        cursor.execute("SELECT * FROM users WHERE id = %s",
                       (session['user']['user_id'],))
        user = cursor.fetchone()
        cursor.close()

    cursor = database.connection.cursor()
    cursor.execute("""
        SELECT
            i.id,
            i.title,
            i.description,
            i.format,
            i.resolution,
            i.uploaded_at,
            i.price,
            i.event_id,
            i.vendor_id,
            i.url,
            COALESCE(
                NULLIF(CONCAT_WS(' ',
                    NULLIF(u.firstName, ''),
                    NULLIF(u.surname,  '')
                ), ''),
                CONCAT('Vendor #', i.vendor_id)
            ) AS vendor_name,
            e.name AS event_name,
            GROUP_CONCAT(DISTINCT c.name ORDER BY c.name SEPARATOR '||') AS categories_csv,
            i.views
        FROM images i
        LEFT JOIN users          u  ON u.id = i.vendor_id
        LEFT JOIN events         e  ON e.id = i.event_id
        LEFT JOIN image_category ic ON ic.image_id = i.id
        LEFT JOIN categories     c  ON c.id = ic.category_id
    """

    filters = []
    params = []

    if like_query:
        filters.append("""
            (
                i.title LIKE %s OR
                COALESCE(u.firstname, '') LIKE %s OR
                COALESCE(u.surname, '') LIKE %s OR
                e.name LIKE %s OR
                c.name LIKE %s
            )
        """)
        params += [like_query] * 5

    if category_filter:
        filters.append("LOWER(c.name) LIKE %s")
        params.append(category_query)

    if filters:
        base_sql += " WHERE " + " AND ".join(filters)

    base_sql += """
        GROUP BY
            i.id, i.title, i.price, i.url, i.resolution, i.uploaded_at,
            i.vendor_id, u.firstName, u.surname, e.name
        ORDER BY i.uploaded_at DESC, i.id DESC
    """)

    items = cursor.fetchall()
    cursor.close()

    #Split categories_csv → list
    for row in items:
        csv = row.get('categories_csv')
        row['categories'] = csv.split('||') if csv else []

    #Get list of all categories for chips
    cur = database.connection.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("SELECT name FROM categories ORDER BY name")
    categories = [row['name'] for row in cur.fetchall()]
    cur.close()

    return render_template(
        'index.html',
        items=items,
        user=user,
        q=search_query,
        categories=categories,
        active_category=category_filter,
        sort=sort
    )



@bp.route('/item_details/<int:id>')
def item_detail(id):
    cursor = database.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('SELECT * FROM images WHERE id = %s', (id,))
    row = cursor.fetchone()
    cursor.execute(
        'SELECT firstname, surname FROM users WHERE id = %s', (row['vendor_id'],))
    vendor_row = cursor.fetchone()
    vendor = f"{vendor_row['firstname']} {vendor_row['surname']}"
    cursor.execute("""SELECT c.name
        FROM image_category AS ic
        JOIN categories     AS c ON c.id = ic.category_id
        WHERE ic.image_id = %s
        ORDER BY c.name;
        """, (id,))
    categories = cursor.fetchall()
    cursor.close()

    if row is None:
        abort(404, description="Image not found")

    image = Image(
        id=row['id'],
        vendor=vendor,
        title=row['title'],
        description=row['description'],
        categories=categories,
        resolution=row['resolution'],
        format=row['format'],
        file_name=f"{row['id']}.{row['format']}" if row['format'] else None,
        uploaded_at=row['uploaded_at'],
        price=row['price'],
        event_id=row['event_id'],
        url=row['url'],
        featured_in=row.get('featured_in') or [],
        tags=row.get('tags') or [],
        views=row.get('views'),
        downloads=row.get('downloads')
    )

    return render_template('item_details.html', item=image)


@bp.route('/register/', methods=['POST', 'GET'])
def register():
    form = RegisterForm()
    if request.method == 'POST':
        if form.validate_on_submit():
            # Check if the user already exists
            user_exists = check_username_exists(form.username.data)
            if user_exists:
                flash('User already exists', 'error')
                return redirect(url_for('main.index'))
            form.password.data = sha256(
                form.password.data.encode()).hexdigest()
            success = add_user(form)
            try:
                success
                flash('Registration successful!')
                return redirect(url_for('main.index'))
            except Exception as e:
                flash(f'Registration failed: {str(e)}', 'error')
            return redirect(url_for('main.index'))
        else:
            for _, errs in form.errors.items():
                for msg in errs:
                    flash(msg, 'error')
            return redirect(url_for('main.index'))

    return render_template('index.html', form=form)


@bp.route('/login/', methods=['POST', 'GET'])
def login():
    form = LoginForm()

    if request.method == 'POST':
        if form.validate_on_submit():
            # form.password.data = sha256(
            #     form.password.data.encode()).hexdigest()
            user, role = check_for_user(form.username.data, form.password.data)
            if not user:
                flash('Invalid username or password', 'error')
                return redirect(url_for('main.index'))

            session['user'] = {
                'user_id': user.info.id,
                'username': user.username,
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

            if role == 'admin' or role == 'vendor':
                return redirect(url_for('vendor.management'))
            else:
                return redirect(url_for('main.index'))
        else:
            for _, errs in form.errors.items():
                for msg in errs:
                    flash(msg, 'error')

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
            INSERT INTO images (title, description, resolution, format, upload_at, price, event_id, vendor_id, url)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            form.title.data,
            form.description.data,
            float(form.price.data),
            image_filename,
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
            SELECT *
            FROM images i
            LEFT JOIN users u ON i.vendor_id = u.id
            ORDER BY i.uploaded_at DESC
        """)
        images = cursor.fetchall()
        cursor.close()
        # cursor = database.connection.cursor()
        # cursor.execute("""
        #     SELECT *
        #     FROM users u
        #     ORDER BY u.updated_at DESC
        # """)
        # users = cursor.fetchall()
        # cursor.close()
    else:
        # Vendor sees only their products
        cursor = database.connection.cursor()
        cursor.execute("""
        SELECT i.*, 
               u.username AS vendor_name,
               GROUP_CONCAT(DISTINCT c.name ORDER BY c.name SEPARATOR '||') AS categories_csv
        FROM images i
        LEFT JOIN users u ON u.id = i.vendor_id
        LEFT JOIN image_category ic ON ic.image_id = i.id
        LEFT JOIN categories c ON c.id = ic.category_id
        WHERE i.vendor_id = %s
        GROUP BY i.id, i.title, i.description, i.resolution, i.format, i.uploaded_at, i.price, i.event_id,
            i.vendor_id, i.url, u.firstName, u.surname, c.name
        ORDER BY i.uploaded_at DESC, i.id DESC
        """, (user_id,))
        images = cursor.fetchall()
        cursor.close()

    return render_template('vendor_management.html', form=form, images=images)
