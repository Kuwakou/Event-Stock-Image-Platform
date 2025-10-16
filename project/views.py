from flask import Blueprint, render_template, request, session, flash, redirect, url_for, abort
from project.models import Image
import os
from hashlib import sha256
from .forms import LoginForm, RegisterForm, AddItemForm, CheckoutForm
from functools import wraps
from project.db import check_for_user, add_user, get_vendor_products
from datetime import datetime
from werkzeug.utils import secure_filename
from project import database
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
    #Get current user if logged in
    user = None
    if session.get('logged_in'):
        cur_user = database.connection.cursor(MySQLdb.cursors.DictCursor)
        cur_user.execute(
            "SELECT * FROM users WHERE user_id = %s",
            (session['user']['user_id'],)
        )
        user = cur_user.fetchone()
        cur_user.close()

    #Get search, category filters, and sort option
    search_query = request.args.get('q', '').strip()
    category_filter = request.args.get('category', '').strip().lower()
    sort = request.args.get('sort', 'latest')

    like_query = f"%{search_query}%" if search_query else None
    category_query = f"%{category_filter}%" if category_filter else None

    cur = database.connection.cursor(MySQLdb.cursors.DictCursor)

    base_sql = """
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
                    NULLIF(u.surname, '')
                ), ''),
                CONCAT('Vendor #', i.uploader_id)
            ) AS vendor_name,
            e.name AS event_name,
            GROUP_CONCAT(DISTINCT c.name ORDER BY c.name SEPARATOR '||') AS categories_csv,
            i.views
        FROM images i
        LEFT JOIN users          u  ON u.id = i.uploader_id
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
            i.uploader_id, u.firstname, u.surname, e.name, i.views
    """

    #Handle sorting
    if sort == 'popular':
        base_sql += " ORDER BY i.views DESC, i.uploaded_at DESC"
    elif sort == 'price-asc':
        base_sql += " ORDER BY i.price ASC, i.uploaded_at DESC"
    elif sort == 'price-desc':
        base_sql += " ORDER BY i.price DESC, i.uploaded_at DESC"
    else:  # default to 'latest'
        base_sql += " ORDER BY i.uploaded_at DESC, i.id DESC"

    cur.execute(base_sql, params)
    items = cur.fetchall()
    cur.close()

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
    cursor.execute('SELECT firstname, surname FROM users WHERE id = %s', (row['uploader_id'],))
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
            form.password.data = sha256(
                form.password.data.encode()).hexdigest()
            # Check if the user already exists
            user = check_for_user(form.username.data, form.password.data)
            if user:
                flash('User already exists', 'error')
                return redirect(url_for('main.register'))
            add_user(form)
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

#show users' cart
@bp.route("/checkout/<int:user_id>", methods=['GET','POST'])
def get_cart(user_id):
    # set database
    cur = database.connection.cursor()
    form = CheckoutForm()    

    #find user's cart
    cur.execute("SELECT id FROM carts WHERE user_id = %s", (user_id,))
    user_cart = cur.fetchone()
    
    if not user_cart:
        return render_template('checkout.html',user_id=user_id,form=form, total_items=0)
    
    #get user_infos from user_id--------------------------
    cur.execute("SELECT username, phonenumber, email FROM users WHERE id =%s", (user_id,))
    user_info = cur.fetchone()
    
    user_infos={
        'name':user_info['username'],
        'phonenumber':user_info['phonenumber'],
        'email':user_info['email']
    }

    #find cart items
    cur.execute("SELECT image_id from cart_items WHERE cart_id = %s", (user_cart['id'],))
    image_id_in_cart= cur.fetchall()
    image_id_in_cart=list(image_id_in_cart)

    #set parameter
    cart_details=[]
    total = 0
    total_items=0

    #integrate details of images
    for ci in image_id_in_cart:
        #collect license_id
        cur.execute("SELECT license_id FROM image_license WHERE image_id = %s", (ci['image_id'],))
        licenseID=cur.fetchall()
        #collect license type
        for lid in licenseID:
            cur. execute("SELECT type FROM licenses WHERE id = %s", (lid['license_id'],))
            licenseName=cur.fetchall()
 
        cur.execute("SELECT category_id FROM image_category WHERE image_id = %s", (ci['image_id'],))
        typeID = cur.fetchall()
        for ti in typeID:
            cur.execute("SELECT name FROM categories WHERE id = %s", (ti['category_id'],))
            typeName=cur.fetchall()

       
        cur.execute("SELECT * FROM images WHERE id = %s", (ci['image_id'],))
        Image_info = cur.fetchall()

        cart_item_clean=[]
        
        for item in Image_info:
            cart_item_clean={
            "image_id": item['id'][0] if isinstance(item['id'],list) else item['id'],
            "title": item['title'][0] if isinstance(item['title'], list ) else item['title'], 
            "price": float(item['price'][0]) if isinstance(item['price'], list) else item['price'],
            "category": typeName,
            "licenses": licenseName,
            "url": item['url'][0] if isinstance(item['url'], list) else item['url']
            }
        
        cart_details.append (cart_item_clean)
        total_items +=1      #TBC 
        total += item['price']
  
    form.username.data = user_info['username']
    form.phonenumber.data=user_info['phonenumber']
    form.email.data=user_info['email']
    
    session['user_id']=user_id
    cur.close() 
    return render_template("checkout.html",user_id=user_id, cart_item = cart_details, 
                           total = round(total,2),total_items=total_items, user_infos=user_infos,form=form)  #total="{:.2f}".format(total)

#remove items by selecting checkbox
@bp.route("/checkout/<int:user_id>/remove", methods=['GET','POST'])
def remove_item(user_id):
    cur = database.connection.cursor()
    images_id = request.form.get('image_id')

    # checking image_id
    if not images_id:
        flash("No image id provided")
        return redirect(url_for("main.get_cart", user_id=user_id))
    
    #find user's cart
    cur.execute("SELECT id FROM carts WHERE user_id = %s", (user_id,))
    user_cart = cur.fetchone()

    if not user_cart:
        flash("No cart found for this user")
        return redirect(url_for("main.remove_item", user_id=user_id))
    
    #find cart_id, image_id
    cur.execute("""
    SELECT ci.cart_id, ci.image_id
    FROM cart_items ci
    JOIN carts c ON ci.cart_id = c.id
    WHERE c.user_id = %s AND ci.image_id = %s
    """, (user_id, images_id))
    result = cur.fetchone()
    print(f"result={result}")

    if result:   #the specific picture will remove from cart, if there is no remains, the page will return to base.html
        cart_id = result['cart_id']
        cur.execute("DELETE FROM cart_items WHERE cart_id = %s AND image_id = %s", (cart_id, images_id))
        database.connection.commit()
        
        
        cur.execute("SELECT image_id FROM cart_items WHERE cart_id=%s", (cart_id,))
        remaining_items = cur.fetchall()
        print(f"remaining_items={remaining_items}")
        cur.close()
        flash("Item removed successfully", "info")    
        
        if not remaining_items:
            flash(
            f'There is nothing in the cart, please choose again. '
            f'<a href="{url_for("main.index")}" class="btn btn-light btn-sm ms-2">Back to Home</a>',
            "warning")
            return redirect(url_for("main.get_cart", user_id=user_id))
        else: 
            return redirect(url_for("main.get_cart", user_id=user_id))
        
    return render_template("checkout.html", user_id=user_id)


#clear cart
@bp.route("/checkout/<int:user_id>/clearcart", methods=["GET","POST"])
def clear_cart(user_id):
    #set up for the database
    cur=database.connection.cursor()
    #clear cart
    if request.method == 'POST':
        cur.execute("SELECT id FROM carts WHERE user_id=%s", (user_id,))
        user_cart = cur.fetchone()

        if user_cart:
            cur.execute("DELETE FROM cart_items WHERE cart_id=%s", (user_cart['id'],))
            cur.execute("DELETE FROM carts WHERE id=%s", (user_cart['id'],))
            database.connection.commit()
            flash("Cart cleared!", "success")
            cur.close()
            return redirect(url_for("main.index"))
        
    
    else: 
        flash("No cart found for this user")
        return redirect(url_for("main.index"))
    
    
#download page after checkout
@bp.route("/checkout/<int:user_id>/download", methods=['GET','POST'])
def get_download(user_id):
    order_details=[]  
    if request.method == 'POST':

        cur=database.connection.cursor()

        cur.execute("SELECT id FROM carts WHERE user_id = %s", (user_id,))
        user_cart_download = cur.fetchone()

        if not user_cart_download:
            cur.close()
            flash("No cart found.")
            return redirect(url_for("main.get_cart", user_id=user_id))
        
        cart_id = user_cart_download['id']
        
        cur.execute("SELECT image_id FROM cart_items WHERE cart_id=%s", (cart_id,))
        image_ids= cur.fetchall()
        print(f"image_ids={image_ids}")
        total_items=len(image_ids)
      
        if not image_ids:
            cur.close()
            flash("Your cart is empty.")
            return redirect(url_for("main.get_cart", user_id=user_id))


        for ci in image_ids:
            cur.execute("SELECT * FROM images WHERE id = %s", (ci['image_id'],))
            Image_info = cur.fetchone()
            
            if Image_info:
                order_details.append({
                "image_id": Image_info['id'],
                "title": Image_info['title'], 
                "price": float(Image_info['price']),
                "url": Image_info['url']
                })
           
        cur.close()

        
        # put data in session
        session['order_details'] = order_details
        session['total_items'] = total_items
        return render_template("cart_download.html", user_id=user_id, order_item=order_details)
        
    
     # ========== GET：show the download page ==========
    print("=== GET START ===")
    order_details = session.get('order_details', [])
    total_items=session.get('total_items',[])
    print(f"order_details from session = {order_details}")

    if not order_details:
        flash("There is something wrong with the download link. Please contact with us.")
        return render_template(
        "cart_download.html",
        user_id=user_id,
        order_item=order_details,
        
    )

    print("=== RENDER TEMPLATE ===")
    return render_template(
        "cart_download.html",
        user_id=user_id,
        order_item=order_details
    )
    
    
@bp.route("/checkout/<int:user_id>/payment", methods=['GET','POST'])
def payment_info(user_id):
    cur=database.connection.cursor()
    form = CheckoutForm()
   
    # find user_infos
    cur = database.connection.cursor()
    cur.execute("SELECT username, phonenumber, email FROM users WHERE id=%s", (user_id,))
    user_info = cur.fetchone()
    cur.execute("SELECT id FROM carts WHERE user_id=%s", (user_id,))
    cart_id=cur.fetchone()
    
    cur.execute("SELECT image_id FROM cart_items WHERE cart_id=%s", (cart_id['id'],))
    order_items_id=cur.fetchall()

    total_amount = 0
    for item in order_items_id:
        cur.execute("SELECT * FROM images WHERE id=%s", (item['image_id'],))
        order_items_info=cur.fetchall()

        #calcaulte the total_amount
        cur.execute("SELECT price FROM images WHERE id=%s", (item['image_id'],))
        price = cur.fetchone()['price']
        total_amount += price
    
    order_items_info = []

    for item in order_items_id:
        cur.execute("SELECT * FROM images WHERE id=%s", (item['image_id'],))
        row = cur.fetchone()       
        order_items_info.append(row)
        session['order_details'] = order_items_info
            
    
    if not user_info:
        flash("User not found!", "warning")
        return redirect(url_for("main.index"))

    # GE user_personal_infos
    if request.method == "GET" and user_info:
        form.username.data = user_info["username"]
        form.phonenumber.data = user_info["phonenumber"]
        form.email.data = user_info["email"]

    # POST form
    if form.validate_on_submit():
        # Get data from form
        username = form.username.data
        phonenumber = form.phonenumber.data
        email = form.email.data
        accountname = form.accountname.data
        cardnumber = form.cardnumber.data
        expiry = form.expiry.data
        cvc = form.cvc.data


        #the status after payment
        payment_status="paid"    
        order_status="completed"
        method="credit_card"


       # Insert data into "orders"
        cur.execute("""
            INSERT INTO orders (user_id, created_at, status, total_amount)
            VALUES (%s,%s,%s,%s)
        """, (user_id, datetime.now(), order_status, total_amount))
        
       #make a new "order_id & payment_id" by orderly
        order_id = cur.lastrowid
        payment_id=cur.lastrowid

       #Insert data into "order_items"
        for item in order_items_info:
            
            cur.execute("SELECT license_id FROM image_license where image_id=%s",(item['id'],))
            licenseid=cur.fetchone()
            
            license_id = licenseid['license_id']
            cur.execute("""
                INSERT INTO order_items (order_id, image_id, license_id, price, quantity) VALUES (%s,%s,%s,%s,%s)
            """, (order_id, item['id'], license_id, item['price'], 1))
     
            
        #Add payments record
        cur.execute("""
            INSERT INTO payments (id,order_id, amount, method, status, paid_at, account_name) VALUES (%s,%s,%s,%s,%s,%s,%s)
        """, (payment_id,order_id, total_amount, method, payment_status, datetime.now(), accountname))
            
        database.connection.commit()
        cur.close()
        flash("Payment Succeed！", "success")
        return redirect(url_for("main.get_download",user_id=user_id))
    
    else:
        flash("There is something wrong with the information, please check and do it again!","warning")
        return  redirect(url_for("main.get_cart", form=form, user_id=user_id))
