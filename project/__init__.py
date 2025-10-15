import os
from flask import Flask, render_template, session
from flask_bootstrap import Bootstrap5
from flask_mysqldb import MySQL

mysql = MySQL()
bootstrap = Bootstrap5()


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR   = os.path.join(BASE_DIR, "static")

#create a function that creates a web application
# a web server will run this web application
def create_app():
    app = Flask(
        __name__,
        template_folder=TEMPLATE_DIR,
        static_folder=STATIC_DIR,
    )
  
    app.secret_key = 'BetterSecretNeeded123'
    
    # MySQL configurations
    app.config['MYSQL_USER'] = 'root'
    app.config['MYSQL_PASSWORD'] = 'Jeonghanwonwoo17'
    app.config['MYSQL_DB'] = 'ifn582'
    app.config['MYSQL_HOST'] = 'localhost'
    app.config['MYSQL_CURSORCLASS'] = 'DictCursor'
    app.config['MYSQL_PORT'] = 3306 

    app.config['SECRET_KEY'] = 'replace_this_with_a_strong_random_secret'  # production: 環境變數

    
    # 初始化 MySQL 與 Bootstrap
    mysql.init_app(app)
    bootstrap.init_app(app)

    #importing modules here to avoid circular references, register blueprints of routes
    from . import views
    app.register_blueprint(views.bp)
    
  


    @app.get("/")
    def index():
        return render_template("index.html")
    
    @app.get("/checkout")
    def checkout():
        return render_template("checkout.html")






    #error page
    @app.errorhandler(404) 
    # inbuilt function which takes error as parameter 
    def not_found(e): 
      return render_template("404.html")

    @app.errorhandler(500)
    def internal_error(e):
      return render_template("500.html")

    return app



    '''
    #test for mysql
    @app.route('/test')
    def test_connection():
        try:
            cur = mysql.connection.cursor()
            cur.execute("SELECT VERSION()")
            version = cur.fetchone()
            cur.close()
            return f"Connected to MySQL, version: {version['VERSION()']}"
        except Exception as e:
            return f"Failed to connect to MySQL: {e}"
    '''