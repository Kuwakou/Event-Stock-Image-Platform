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


#show index.html
@bp.route("/")
def index():
    return render_template("index.html")

# @bp.route("/checkout/")
# def checkout():
#     return render_template("checkout.html")

#show users' cart
@bp.route("/checkout/<int:user_id>", methods=['GET','POST'])
def get_cart(user_id):
    # 建立資料庫 cursor
    cur = mysql.connection.cursor()
    form = CheckoutForm()    #避免payment_info()無法進行, 因為都是render到checkout.html


    #find user's cart
    cur.execute("SELECT id FROM carts WHERE user_id = %s", (user_id,))
    user_cart = cur.fetchone()
    
    
    if not user_cart:
        return render_template('checkout.html',user_id=user_id,form=form, total_items=0)
        #flash("Cart is empty!")
        #return redirect(url_for('main.index'))

    #get user_infos from user_id--------------------------
    cur.execute("SELECT username, phonenumber, email FROM users WHERE id =%s", (user_id,))
    user_info = cur.fetchone()
    #print(f"user_info={user_info}")
    print (1)
    
    user_infos={
        'name':user_info['username'],
        'phonenumber':user_info['phonenumber'],
        'email':user_info['email']
    }
    print(f"user_info={user_infos['name']}")
    #-----------------------------------------------------


    #find cart items
    cur.execute("SELECT image_id from cart_items WHERE cart_id = %s", (user_cart['id'],))
    image_id_in_cart= cur.fetchall()
    image_id_in_cart=list(image_id_in_cart)
    #print(image_id_in_cart)            #Result: [{'image_id': 1}, {'image_id': 3}]
    #print(type(image_id_in_cart))      #Result: <class 'list'> 

    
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
        
        cart_details.append (cart_item_clean)
        total_items +=1      #TBC 
        total += item['price']

          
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
        return render_template("checkout.html", cart_items=cart_items, total_items=total_items, user_id=user_id)
  
    form.username.data = user_info['username']
    form.phonenumber.data=user_info['phonenumber']
    form.email.data=user_info['email']
    
    session['user_id']=user_id
    cur.close()  # 記得關閉 cursor
    return render_template("checkout.html",user_id=user_id, cart_item = cart_details, 
                           total = round(total,2),total_items=total_items, selected_items = selected_items, user_infos=user_infos,form=form)  #total="{:.2f}".format(total)

#remove items by selecting checkbox
@bp.route("/checkout/remove", methods=['GET','POST'])
def remove_item():
    images_id = request.form.get('image_id')
    user_id = session.get('user_id')
    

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
            flash(
            f'There is nothing in the cart, please choose again. '
            f'<a href="{url_for("main.index")}" class="btn btn-light btn-sm ms-2">Back to Home</a>',
            "warning")
            return render_template("base.html", show_flash = True)  # 如果空了回訊息頁面 
        else: 
            print(3) 
            return redirect(url_for("main.get_cart", user_id=user_id))
            #return render_template("checkout.html", user_id=user_id, show_flash = True)  # 如果空了回訊息頁面 
             
    else:
        
        cur.close()   
        flash("Item not found in cart, please go back to the homepage for selection, thx!"  '<a href="' + url_for("main.index") + '"  class="btn btn-light btn-sm ms-2">Back to Home</a>', 'info' ) 
        print(4) 
        return redirect(url_for("main.get_cart", user_id=user_id))

#clear cart
@bp.route("/checkout/<int:user_id>/clearcart", methods=["GET","POST"])
def clear_cart(user_id):
    #set up for the database
    cur=mysql.connection.cursor()
    #clear cart
    if request.method == 'POST':
        cur.execute("SELECT id FROM carts WHERE user_id=%s", (user_id,))
        user_cart = cur.fetchone()

        if user_cart:
            cur.execute("DELETE FROM cart_items WHERE cart_id=%s", (user_cart['id'],))
            mysql.connection.commit()
            flash("Cart cleared!", "success")
            cur.close()
            return redirect(url_for("main.index"))
    else: 
        flash("No cart found for this user")
        return redirect(url_for("main.index"))
    
    
#download page after checkout
@bp.route("/checkout/<int:user_id>/download", methods=['GET','POST'])
def get_download(user_id):
    order_details=[]  #先初始化，避免使用GET的時候無法定義
    if request.method == 'POST':
        #user_id =  session.get('user_id')
        #set up for database
        cur=mysql.connection.cursor()
        
        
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
        total_items=len(image_ids)
        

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
           
        cur.close()

        
        
        # ✅ 把資料存進 session（如果你想重整後還存在）
        #session['order_details'] = order_details
        #session['user_id'] = user_id
        print(4)
        #return redirect(url_for("main.get_download", user_id=user_id, order_item=order_details, show_modal=True))
        return render_template("cart_download.html", user_id=user_id, order_item=order_details, show_modal=True, total_items=total_items)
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
    
    
@bp.route("/checkout/<int:user_id>/payment", methods=['GET','POST'])
def payment_info(user_id):
    cur=mysql.connection.cursor()
    form = CheckoutForm()

    # 從資料庫取得 user_infos
    cur = mysql.connection.cursor()
    cur.execute("SELECT username, phonenumber, email FROM users WHERE id=%s", (user_id,))
    user_info = cur.fetchone()
    cur.execute("SELECT id FROM carts WHERE user_id=%s", (user_id,))
    cart_id=cur.fetchone()
    cur.execute("SELECT image_id FROM cart_items WHERE cart_id=%s", (cart_id['id'],))
    order_items_id=cur.fetchall()
    print(f"order_items={order_items_id}")
    for item in order_items_id:
        cur.execute("SELECT * FROM images WHERE id=%s", (item['image_id'],))
        order_items_info=cur.fetchall()
        print(f"order_items_info={order_items_info}")
    
    print(1)
    #calcaulte the total_amount
    total_amount=sum([item['price'] for item in order_items_info])
    print(f"total_amount={total_amount}")
    #-----------------------------------------

    if not user_info:
        flash("User not found!", "warning")
        return redirect(url_for("main.index"))

    # GET 預填資料
    if request.method == "GET" and user_info:
        form.username.data = user_info["username"]
        form.phonenumber.data = user_info["phonenumber"]
        form.email.data = user_info["email"]

    # POST 處理表單
    if form.validate_on_submit():
        # 可以取得表單資料
        username = form.username.data
        phonenumber = form.phonenumber.data
        email = form.email.data
        accountname = form.accountname.data
        cardnumber = form.cardnumber.data
        expiry = form.expiry.data
        cvc = form.cvc.data


        #設定付款成功
        payment_status="paid"    
        order_status="completed"

         # 4. Insert 資料到 orders
        cur.execute("""
            INSERT INTO orders (user_id, created_at, status, total_amount)
            VALUES (%s,%s,%s,%s)
        """, (user_id, datetime.now(), order_status, total_amount))
        order_id = cur.lastrowid   #cart_id is auto increment

         # 5. Insert 每個 order_item
        for item in order_items_info:
            cur.execute("SELECT license_id FROM image_license where image_id=%s",(item['id'],))
            licenseid=cur.fetchone()
            print(f"licenseid={licenseid}")
            # 2️⃣ 假設只取第一個 license，如果有多個也可以用迴圈插入
            if licenseid:
                license_id = licenseid['license_id']
            else:
                license_id = None  # 或你預設的 license_id
            cur.execute("""
                INSERT INTO order_items (order_id, image_id, license_id, price, quantity) VALUES (%s,%s,%s,%s,%s)
            """, (order_id, item['id'], license_id, item['price'], 1))

        cur.connection.commit()
        flash("付款成功！", "success")

        

        return redirect(url_for("main.index"))

        
        
    print(2)
   

    # ------------------------------
   

    cur.close()
    print(4)
    #--------
    #6. Insert 每個 Payment



    # # ------------------------------
    # # 6. 可選: 刪除已購買的 cart_items
    # cur.execute(f"DELETE ci FROM cart_items ci JOIN carts c ON ci.cart_id = c.id WHERE c.user_id = %s AND ci.image_id IN ({format_strings})",
    #             [user_id] + selected_items)

    # mysql.connection.commit()
    # cur.close()

    # flash(f"Checkout successful! Total: ${total_price}", "success")
    # return redirect(url_for("main.get_download", user_id=user_id))

    # # GET 顯示頁面
    # return render_template("checkout.html", user_id=user_id)
    form.username.data = user_info['username']
    form.phonenumber.data=user_info['phonenumber']
    form.email.data=user_info['email']
    print(user_info['username'])
    return render_template("checkout.html", form=form, user_id=user_id)

