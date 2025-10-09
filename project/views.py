from flask import Blueprint, render_template, request, session, flash
from flask import url_for, redirect


from project.forms import CheckoutForm
from project.models import Image, License, Category, Image_category, Image_license
from project.models import CartItem, Cart, Order, OrderItem
from project.models import User, Payment
from . import mysql

#set up Blueprint   
bp = Blueprint("main", __name__)

#show users' cart
@bp.route("/checkout/<int:user_id>", methods=['GET','POST'])
def get_cart(user_id):
    # 建立資料庫 cursor
    cur = mysql.connection.cursor()

    #find user's cart
    cur.execute("SELECT id FROM carts WHERE user_id = %s", (user_id,))
    user_cart = cur.fetchone()
    
    if not user_cart:
        cur.close
        return("Cart is empty!")
        #flash("Cart is empty!")
        #return redirect(url_for('main.index'))
    
    #cart_id = user_cart['id']

    #find cart items
    cur.execute("SELECT image_id from cart_items WHERE cart_id = %s", (user_cart['id'],))
    image_id_in_cart= cur.fetchall()
    
    #print(image_id_in_cart)


    #integrate details of images
    cart_details=[]
    total = 0
    for ci in image_id_in_cart:
        cur.execute("SELECT * FROM images WHERE id = %s", (id,))
        img = cur.fetchall()
        print (img)
        #find the license for the image (TBC for the data)
        cur.execute("SELECT license_id FROM image_licenses WHERE image_id = %s", (img['id']))
        license_id=cur.fetchall()
        cur.execute("SELECT * FROM licenses WHERE id = %s", (license_id,))
        type_license = cur.fetchall()

        #build cart items details
        cart_item={
            "images": img,  #TBC for the real image from database
            "title": img["title"],
            "description": img["description"],
            "price": img["price"],
            "category": img.get("category", ""),
            "licenses": type_license,
            "format": img['format']
        }

        cart_details.append (cart_item)
        total += img['price']
        
    #session['user_id']=user_id
    cur.close()  # 記得關閉 cursor
    
    return render_template("checkout.html",cart_item = cart_details, total = round(total,2) ) #total="{:.2f}".format(total)


'''
@bp.route('/checkout/<int:user_id>', methods=['GET','POST'])
def get_cart(user_id):
    # 建立資料庫 cursor
    cur = mysql.connection.cursor()

    # find user's id
    cur.execute("SELECT id FROM cart WHERE userID = %s", ('user_id',))
    row = cur.fetchone()
    #if not row:
        #return ("Cart is empty!")
    #cart_id = row['id']

    cur.execute("SELECT imageID FROM cartitem WHERE cartId = %s", ('cart_id',))
    all_image_id_in_cart=[]
    all_image_id_in_cart = cur.fetchall()

    #integrate details of images
    cart_details=[]
    total = 0
    for ci in all_image_id_in_cart :
        image_id = ci['imageID']
        #query for info of images
        cur.execute("SELECT format, title, price FROM image WHERE id = %s", (image_id,))
        image = cur.fetchone()
        if not image:
            continue
        #query for license
        cur.execute("SELECT license_id FROM image_license WHERE image_id = %s", (image_id,))
        licenses = cur.fetchall()
       
        #query for category
        cur.execute("SELECT category_id FROM image_category WHERE image_id  = %s", (image_id),)
        categories = cur.fetchall()
        
        #integration
        cart_item={
            'image': image,
            'licenses' : licenses,
            'categories': categories, 
        }
        cart_details.append(cart_item)
        total += float(image['price'])

    
    cur.close()  # 記得關閉 cursor
    return render_template('checkout.html', cart_items = cart_details, total = round(total,2)) #total="{:.2f}".format(total)
    

'''
     
'''
        # 若使用者按下付款
        if request.method == 'POST':
            cur.execute(
                "INSERT INTO orders (user_id, total_amount, status) VALUES (%s, %s, %s)",
                (session.get('user_id'), total, 'Pending')
            )
            mysql.connection.commit()
            flash("Order placed successfully!", "success")
            return redirect(url_for('views.order_success'))
        
        return render_template('checkout.html', cart_items=cart_items, total=total)

    except Exception as e:
        print(f"❌ MySQL Error: {e}")
        flash("Something went wrong with checkout.", "danger")
        return redirect(url_for('main.checkout', user_id=user_id))
    
'''




'''
def get_back_to_index():
    return render_template('index.html')
'''
'''
@bp.route("/checkout/delete/", methods=['POST'])
def delete_item():
    images_id = request.values.get('image_id')
    user_id =  session.get('user_id')

    if not user_id:
        flash("No user exists.")
        return redirect(url_for("main.show_cart", user_id=1))  # 假設測試時預設 user_id=1

    # find user's cart
    user_cart = next((c for c in carts if c['user_id'] == user_id), None)
    if not user_cart:
        return redirect(url_for("main.show_cart", user_id=user_id))

    # find the item need to be delete
    item_to_remove = next((i for i in cart_items if i['cart_id'] == user_cart['id'] ), None)

    if item_to_remove:
        cart_items.remove(item_to_remove)

    # check if there is anything in the cart
    remaining_items = [ci for ci in cart_items if ci['cart_id'] == user_cart['id']]
    count = 0
    total_items=0
    for c in remaining_items:
        count +=1
    #total_items= count   #calculate how many items in cart
    
    
    if not remaining_items:
        return render_template("index.html")   # 如果空了回首頁

    return redirect(url_for("main.show_cart", user_id=user_id))


#select items in cart for payment
@bp.route("/checkout/select/", methods=['GET','POST'])
def choose_item():    
    images_id = request.values.get('images_id')
    user_id = session.get('users_id')
    item_to_choose = next(())

'''




'''

@bp.route('/payment', methods=['GET','POST'])
def payment():
    print('Name={}\n Mobile number={} \n Address={} \n Account name={} \n Card number={}'\
          .format(request.values.get('name'), request.values.get('mobileNumber'), request.values.get('address'), \
                  request.value.get('accName'), request.value.get('cardNumber')))
    
    return render_template('payment.html')
'''

