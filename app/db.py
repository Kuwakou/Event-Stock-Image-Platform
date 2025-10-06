
from flask_mysqldb import MySQL
import MySQLdb.cursors

mysql = MySQL()

def init_mysql(app):
    app.config.setdefault('MYSQL_HOST', app.config.get('MYSQL_HOST'))
    app.config.setdefault('MYSQL_PORT', app.config.get('MYSQL_PORT'))
    app.config.setdefault('MYSQL_USER', app.config.get('MYSQL_USER'))
    app.config.setdefault('MYSQL_PASSWORD', app.config.get('MYSQL_PASSWORD'))
    app.config.setdefault('MYSQL_DB', app.config.get('MYSQL_DB'))
    mysql.init_app(app)

def get_dict_cursor():
    # Returns a DictCursor; caller is responsible for closing the cursor.
    conn = mysql.connection
    return conn.cursor(MySQLdb.cursors.DictCursor)
