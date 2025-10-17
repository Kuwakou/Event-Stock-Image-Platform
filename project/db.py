from flask import session,redirect,url_for
from project import database
from project.models import Image
from project.models import UserAccount, UserInfo
from hashlib import sha256


def check_for_user(username, password):
    cursor = database.connection.cursor()
    cursor.execute("""
        SELECT id, username, password_hash, email, firstName, surname, role
        FROM users
        WHERE username = %s AND password_hash = %s
    """, (username, password))
    row = cursor.fetchone()
    cursor.close()
    if row:
        user = UserAccount(row['username'], row['password_hash'], row['email'],
                           UserInfo(str(row['id']), row['firstName'], row['surname'],
                                    row['email'], row['role']))

        return user, row['role']
    return None, None


def check_username_exists(username):
    """Check if username already exists"""
    cursor = database.connection.cursor()
    cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
    row = cursor.fetchone()
    cursor.close()
    exists = row is not None
    return exists


def get_user_role(id):
    """Get user role"""
    cursor = database.connection.cursor()
    cursor.execute("SELECT role FROM users WHERE id = %s", (id,))
    row = cursor.fetchone()
    cursor.close()
    return row['role'] if row else None


def add_user(form):
    cursor = database.connection.cursor()
    try:
        user = cursor.execute("""
        INSERT INTO users (username, password_hash, email, firstName, surname, role)
        VALUES (%s, %s, %s, %s, %s, %s)
        """, (form.username.data, form.password.data, form.email.data,
              form.firstname.data, form.surname.data, form.role.data))
        database.connection.commit()
        cursor.close()
        return True
    except Exception as e:
        database.connection.rollback()
        cursor.close()
        raise e


def get_all_users():
    """Get all users (For admin view)"""
    cursor = database.connection.cursor()
    cursor.execute(
        """SELECT id, username, email, firstName, surname, role FROM users ORDER BY id DESC""")
    users = cursor.fetchall()
    cursor.close()
    return users

def get_current_user():
    user = session.get('user')
    if not user:
        return redirect(url_for('main.index'))
    return user

def get_current_user_id():
    user = get_current_user()
    return user['user_id']

def get_current_user_role():
    user = get_current_user()
    return user['role']