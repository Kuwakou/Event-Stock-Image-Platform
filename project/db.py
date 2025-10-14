from project import database
from project.models import Image
from project.models import UserAccount, UserInfo
from hashlib import sha256


def get_images():
    # Create a cursor to interact with the database
    cursor = database.connection.cursor(dictionary=True)

    #Execute SQL query to fetch all image records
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
            events.location  -- ✅ location comes from the events table
            categories.name      
        FROM images
        LEFT JOIN events ON images.event_id = events.id
                   LEFT JOIN categories ON images.event_id = categories.id
    ''')

    #Fetch all results
    rows = cursor.fetchall()
    print("Fetched results:\n",
          "\n".join(["\t" + str(row) for row in rows])
          )

    # Convert each row into an Image dataclass instance
    images = [
        Image(
        id=row['id'],
        title=row['title'],
        description=row['description'],
        resolution=row['resolution'],
        format=row['format'],
        file_name=f"{row['id']}.{row['format']}",
        uploaded_at=row['uploaded_at'],
        price=row['price'],
        event_id=row['event_id'],
        uploader_id=row['uploader_id'],
        url=row['url'],
        views=row['views'],
        location=row['location'],
        downloads=row['downloads'],
        name=row['name'],
        )
        for row in rows
    ]

    print("After transforming:\n",
          "\n".join(["\t" + str(image) for image in images])
          )

    # Close cursor to avoid leaks
    cursor.close()
    return images


def check_for_user(username, password):
    cursor = database.connection.cursor()
    cursor.execute("""
        SELECT user_id, username, user_password, email, firstname, surname
        FROM users
        WHERE username = %s AND user_password = %s
    """, (username, password))
    row = cursor.fetchone()
    cursor.close()
    if row:
        return UserAccount(row['username'], row['user_password'], row['email'],
                           UserInfo(str(row['user_id']), row['firstname'], row['surname'],
                                    row['email'], row['role']))
    return None


def is_admin(user_id):
    if user_id == 1:
        return True  # user_id 1 is always admin
    cursor = database.connection.cursor()
    cursor.execute("SELECT role FROM users WHERE user_id = %s", (user_id,))
    row = cursor.fetchone()
    cursor.close()
    return True if row else False


def is_vendor(user_id):
    """Check if a user is a vendor based on their user_id."""
    cursor = database.connection.cursor()
    cursor.execute("SELECT role FROM users WHERE user_id = %s", (user_id,))
    row = cursor.fetchone()
    cursor.close()
    return row and row['role'] == 'vendor'


def is_customer(user_id):
    """check if a user is a customer based on their user_id."""
    cursor = database.connection.cursor()
    cursor.execute("SELECT * FROM admins WHERE user_id = %s", (user_id,))
    row = cursor.fetchone()
    cursor.close()
    return row and row['role'] == 'customer'


def get_user_role(user_id):
    """Get user role"""
    cursor = database.connection.cursor()
    cursor.execute("SELECT role FROM users WHERE user_id = %s", (user_id,))
    row = cursor.fetchone()
    cursor.close()
    return row['role'] if row else None


def add_user(form):
    print(0)
    cursor = database.connection.cursor()
    user = cursor.execute("""
        INSERT INTO users (username, user_password, email, firstname, surname, role)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (form.username.data, form.password.data, form.email.data,
          form.firstname.data, form.surname.data, form.role.data))
    database.connection.commit()
    print("Inserted user:", user)
    cursor.close()


def get_product(product_id):
    """Get one product by its ID."""
    cursor = database.connection.cursor()
    cursor.execute("SELECT * FROM images WHERE id = %s", (product_id,))
    product = cursor.fetchone()
    cursor.close()
    return product


def get_all_products():
    """Get all products"""
    cursor = database.connection.cursor()
    cursor.execute("""
        SELECT images.* as vendor_name, user.firstname, user.surname
        FROM images
        JOIN users ON images.vendor_id = user.user_id
        WHERE prouduct.is_active = 1
        ORDER BY images.created_at DESC
    """)
    images = cursor.fetchall()
    cursor.close()
    return images


def get_vendor_products(vendor_id):
    """Get all products for single vendor"""
    cursor = database.connection.cursor()
    cursor.execute(
        """SELECT * FROM products WHERE vendor_id = %s ORDER BY created_at DESC """, (vendor_id,))
    products = cursor.fetchall()
    cursor.close()
    return products


def get_all_users():
    """Get all users (For admin view)"""
    cursor = database.connection.cursor()
    cursor.execute(
        """SELECT user_id, username, email, firstname, surname, role FROM users ORDER BY user_id DESC""")
    users = cursor.fetchall()
    cursor.close()
    return users
