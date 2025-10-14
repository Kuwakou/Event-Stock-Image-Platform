from flask import Blueprint, render_template, request, session, flash
from flask import url_for, redirect


from project.forms import CheckoutForm
from project.models import Images, License, Category, Image_category, Image_license
from project.models import Cart_items, Carts, Order, OrderItem
from project.models import User, Payment
from . import mysql
from decimal import Decimal
from datetime import datetime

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
    image_id_in_cart=list(image_id_in_cart)
    #print(image_id_in_cart)            #Result: [{'image_id': 1}, {'image_id': 3}]
    #print(type(image_id_in_cart))      #Result: <class 'list'> 

    '''
    #清空購物車-------------------------------------
    if request.method == 'POST':
        print("POST RECEIVED!")
        clear_cart_user_id = request.form.get('clear_cart')  # 從 hidden input 拿到 user_id
        print("clear_cart_user_id =", clear_cart_user_id)
        if clear_cart_user_id:
            # 查詢這個使用者的 cart
            cur.execute("SELECT id FROM carts WHERE user_id=%s", (clear_cart_user_id,))
            user_cart = cur.fetchone()
            if user_cart:
                cart_id = user_cart[0]
                cur.execute("DELETE FROM cart_items WHERE cart_id=%s", (cart_id,))
                mysql.connection.commit()
                flash("Cart cleared!", "success")
            return redirect(url_for("main.get_cart", user_id=user_id))
    

        # GET 方法顯示購物車
        cur.execute("SELECT * FROM cart_items WHERE cart_id=(SELECT id FROM carts WHERE user_id=%s)", (user_id,))
        cart_items = cur.fetchall()
        total_items = len(cart_items)

        return render_template("cart.html", cart_items=cart_items, total_items=total_items, user_id=user_id)
    #-----------------------------------------------

    '''
    # -------------------------------
    # 如果是 POST，取得勾選的 items
    
    if request.method == 'POST':
        selected_items = request.form.getlist('selected_items')
        session['selected_items'] = selected_items
        return redirect(url_for("main.get_cart", user_id=user_id))

    # -------------------------------
    # 3. 從 session 取回已勾選項目
    selected_items = session.get('selected_items', [])

    

    #integrate details of images
    cart_details=[]
    total = 0
    total_items=0


    for ci in image_id_in_cart:
        #print(ci['image_id'])   #Result: 1 , 3
        #find the license for the image (TBC for the data)
        cur.execute("SELECT license_id FROM image_license WHERE image_id = %s", (ci['image_id'],))
        licenseID=cur.fetchall()
        #print(licenseID)
        for lid in licenseID:
            cur. execute("SELECT type FROM licenses WHERE id = %s", (lid['license_id'],))
            licenseName=cur.fetchall()
            #print(licenseName)    #Result:({'license_id': 1}, {'license_id': 2})　　
                                #Result:　({'license_id': 2},)
        
        cur.execute("SELECT category_id FROM image_category WHERE image_id = %s", (ci['image_id'],))
        typeID = cur.fetchall()
        for ti in typeID:
            cur.execute("SELECT name FROM categories WHERE id = %s", (ti['category_id'],))
            typeName=cur.fetchall()
            #print(typeName)
        #print(typeID)       #Result: ({'category_id': 3}, {'category_id': 4})
       
        cur.execute("SELECT * FROM images WHERE id = %s", (ci['image_id'],))
        Image_info = cur.fetchall()
        #print(Image_info)    #Result: ({'id': 3, 'title': 'Festival Crowd', 'description': 'Sydney Opera', 'resolution': '3840x2160', 'format': 'jpg', 'uploaded_at': datetime.date(2025, 9, 7), 'price': Decimal('11.50'), 'event_id': 1, 'uploader_id': 4, 'url': 'category_australia.jpg'},)
        #Image_info_dict=dict(Image_info)
        #Image_info_dict.append(typeName, licenseName)
        #print(f"Image_info={Image_info}")
        
        #build cart items details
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
        #print(cart_item_clean)
        
        cart_details.append (cart_item_clean)
        #print(f"cart_details={cart_details}")
        total_items +=1      #TBC 

    for item in cart_details:
        if str(item['image_id']) in selected_items:
            total += item['price']
            #print(f"total={total}")
        #print(f"item={item}")
    '''        
    #清空購物車-------------------------------------
    if request.method == 'POST':
        print("POST RECEIVED!")
        clear_cart_user_id = request.form.get('clear_cart')  # 從 hidden input 拿到 user_id
        print("clear_cart_user_id =", clear_cart_user_id)
        if clear_cart_user_id:
            # 查詢這個使用者的 cart
            cur.execute("SELECT id FROM carts WHERE user_id=%s", (clear_cart_user_id,))
            user_cart = cur.fetchone()
            if user_cart:
                cart_id = user_cart[0]
                cur.execute("DELETE FROM cart_items WHERE cart_id=%s", (cart_id,))
                mysql.connection.commit()
                flash("Cart cleared!", "success")
            return redirect(url_for("main.get_cart", user_id=user_id))
    

        # GET 方法顯示購物車
        cur.execute("SELECT * FROM cart_items WHERE cart_id=(SELECT id FROM carts WHERE user_id=%s)", (user_id,))
        cart_items = cur.fetchall()
        total_items = len(cart_items)

        return render_template("cart.html", cart_items=cart_items, total_items=total_items, user_id=user_id)
    #-----------------------------------------------
    '''
    
    session['user_id']=user_id
    cur.close()  # 記得關閉 cursor
    return render_template("checkout.html",user_id=user_id, cart_item = cart_details, 
                           total = round(total,2),total_items=total_items, selected_items = selected_items)  #total="{:.2f}".format(total)

#remove items by selecting checkbox
@bp.route("/checkout/remove", methods=['GET','POST'])
def remove_item(image_id):
    images_id = request.form.get('image_id')
    print (0)
    user_id = session.get('user_id')
    print(f"get_images_id={images_id}")

    print(1)
    # 確認有 image_id
    if not images_id:
        flash("No image id provided")
        return redirect(url_for("main.get_cart", user_id=user_id))
    
     # 建立資料庫 cursor
    cur = mysql.connection.cursor()

    #find user's cart
    cur.execute("SELECT id FROM carts WHERE user_id = %s", (user_id,))
    user_cart = cur.fetchone()

    
    
    if not user_cart:
        flash("No cart found for this user")
        return redirect(url_for("main.get_cart", user_id=user_id))
    
    print(2)

    #find cart_id, image_id
    cur.execute("""
    SELECT ci.cart_id, ci.image_id
    FROM cart_items ci
    JOIN carts c ON ci.cart_id = c.id
    WHERE c.user_id = %s AND ci.image_id = %s
    """, (user_id, images_id))
    result = cur.fetchone()
    print(f"result={result}")

    if result:   #如果user執行remove鈕後，該圖片會從購物車刪除，若購物車沒有照片，會跳轉到base.html畫面
        cart_id = result['cart_id']
        cur.execute("DELETE FROM cart_items WHERE cart_id = %s AND image_id = %s", (cart_id, images_id))
        mysql.connection.commit()
        
        
        cur.execute("SELECT image_id FROM cart_items WHERE cart_id=%s", (cart_id,))
        remaining_items = cur.fetchall()
        print(f"remaining_items={remaining_items}")
        cur.close()
        flash("Item removed successfully", "info")    #要想如何消掉, 關閉的按鈕重複了

        if not remaining_items:
            flash("There is nothing in the cart, pleaes choose again.", "warning")
            return render_template("base.html", show_flash = True)  # 如果空了回訊息頁面 
        else: 
            print(3) 
            return redirect(url_for("main.get_cart", user_id=user_id))
            #return render_template("checkout.html", user_id=user_id, show_flash = True)  # 如果空了回訊息頁面 
             
    else:
        
        cur.close()   
        flash("Item not found in cart, please go back to the homepage for selection, thx!", 'info' ) 
        print(4) 
        return redirect(url_for("main.get_cart", user_id=user_id))


    

#download page after checkout
@bp.route("/checkout/<int:user_id>/download", methods=['GET','POST'])
def get_download(user_id):
    order_details=[]  #先初始化，避免使用GET的時候無法定義
    if request.method == 'POST':
        #user_id =  session.get('user_id')
        #set up for database
        cur=mysql.connection.cursor()
        
        print(1)
        #find user's cart (same with def remove_item())
        cur.execute("SELECT id FROM carts WHERE user_id = %s", (user_id,))
        user_cart_download = cur.fetchone()
        print(f"user_cart_download={user_cart_download}")

        if not user_cart_download:
            cur.close()
            flash("No cart found.")
            return redirect(url_for("main.get_cart", user_id=user_id))

        print(2)

        cart_id = user_cart_download['id']
        print(f"cart_id= {cart_id}")

        #find cart_id, image_id by user_id
        #cur.execute("SELECT ci.cart_id, ci.image_id FROM cart_items ci JOIN carts on ci.cart_id = c.id WHERE c.user_id= %s", (user_id,))
        
        cur.execute("SELECT image_id FROM cart_items WHERE cart_id=%s", (cart_id,))
        image_ids= cur.fetchall()
        print(f"image_ids={image_ids}")


        print(3)
            # 如果購物車是空的
        if not image_ids:
            cur.close()
            flash("Your cart is empty.")
            return redirect(url_for("main.get_cart", user_id=user_id))

        ### same with def get_cart() ### (Change to Class)
        #build cart items details
        for ci in image_ids:
            cur.execute("SELECT * FROM images WHERE id = %s", (ci['image_id'],))
            Image_info = cur.fetchone()
            if Image_info:
                order_details.append({
                "image_id": Image_info['id'],
                "title": Image_info['title'], 
                "price": float(Image_info['price']),
                #"category": typeName,
                #"licenses": licenseName,
                "url": Image_info['url']
                })
            print(f"Image_info={Image_info}")
            print(type(Image_info))
            print(f"order_details={order_details}")
            print(type(order_details))
        cur.close()
        
        # ✅ 把資料存進 session（如果你想重整後還存在）
        #session['order_details'] = order_details
        #session['user_id'] = user_id
        print(4)
        #return redirect(url_for("main.get_download", user_id=user_id, order_item=order_details, show_modal=True))
        return render_template("cart_download.html", user_id=user_id, order_item=order_details, show_modal=True)
        # ✅ POST 完成後 redirect，避免表單重送問題
        
    
     # ========== GET：顯示下載頁面（或重新整理頁面） ==========
    print("=== GET START ===")
    order_details = session.get('order_details', [])
    print(f"order_details from session = {order_details}")

    if not order_details:
        # 如果沒有資訊，代表直接用 GET 進來
        flash("No order details found. Please checkout again.")
        return redirect(url_for("main.get_cart", user_id=user_id))

    print("=== RENDER TEMPLATE ===")
    return render_template(
        "cart_download.html",
        user_id=user_id,
        order_item=order_details,
        show_modal=True
    )
        
    #return redirect(url_for("main.get_download", user_id=user_id, order_item=order_details, show_modal=True))
    #return render_template("checkout.html", user_id=user_id, order_item=order_details, show_modal=True)
    
    
     # ---------- GET 進來這裡 ----------
    # ✅ 從 session 拿資料 (或重新查也可以)
    #return redirect(url_for("main.get_cart", user_id=user_id, order_item=order_details, show_modal=True))
    
    

@bp.route("/checkout/<int:user_id>/order", methods=['GET','POST'])
def order(user_id):
    if request.method == 'POST':
        # ------------------------------
        # 1. 取得顧客資料
        name = request.form.get('name')
        mobile = request.form.get('mobileNumber')
        address = request.form.get('address')
        acc_name = request.form.get('accName')
        card_number = request.form.get('cardNumber')
        expiry = request.form.get('expiry')
        cvc = request.form.get('cvc')
        selected_items = session.get('selected_items', [])

        # ------------------------------
        # 2. 驗證資料完整性
        if not all([name, mobile, address, acc_name, card_number, expiry, cvc, selected_items]):
            flash("Please fill all fields and select at least one item.", "warning")
            return redirect(url_for("main.get_cart", user_id=user_id))

        # ------------------------------
        # 3. 計算總金額
        cur = mysql.connection.cursor()
        format_strings = ','.join(['%s'] * len(selected_items))
        cur.execute(f"SELECT image_id, price FROM cart_items ci JOIN carts c ON ci.cart_id = c.id WHERE c.user_id = %s AND ci.image_id IN ({format_strings})",
                    [user_id] + selected_items)
        items = cur.fetchall()

        if not items:
            flash("Selected items not found in your cart.", "warning")
            cur.close()
            return redirect(url_for("main.get_cart", user_id=user_id))

        total_price = sum([Decimal(item['price']) for item in items])

        # ------------------------------
        # 4. Insert 資料到 orders
        cur.execute("""
            INSERT INTO orders (user_id, name, mobile, address, acc_name, card_number, expiry, cvc, total_price, created_at)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (user_id, name, mobile, address, acc_name, card_number, expiry, cvc, total_price, datetime.now()))
        order_id = cur.lastrowid

        # ------------------------------
        # 5. Insert 每個 order_item
        for item in items:
            cur.execute("""
                INSERT INTO order_items (order_id, image_id, price) VALUES (%s,%s,%s)
            """, (order_id, item['image_id'], item['price']))

        # ------------------------------
        # 6. 可選: 刪除已購買的 cart_items
        cur.execute(f"DELETE ci FROM cart_items ci JOIN carts c ON ci.cart_id = c.id WHERE c.user_id = %s AND ci.image_id IN ({format_strings})",
                    [user_id] + selected_items)

        mysql.connection.commit()
        cur.close()

        flash(f"Checkout successful! Total: ${total_price}", "success")
        return redirect(url_for("main.get_download", user_id=user_id))

    # GET 顯示頁面
    return render_template("checkout.html", user_id=user_id)

