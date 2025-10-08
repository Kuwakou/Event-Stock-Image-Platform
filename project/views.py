from flask import Blueprint, render_template, request, session, flash
# from miltontours.db import get_tours, get_orders, get_order
# from miltontours.db import get_cities, get_city, get_tours_for_city

# from miltontours.forms import CheckoutForm

bp = Blueprint('main', __name__)


@bp.route('/')
def index():
    return render_template('index.html', cities = get_cities())

@bp.route('/tours/<int:cityid>/')
def citytours(cityid):
    citytours = get_tours_for_city(cityid)
    return render_template('citytours.html', tours = citytours, city= get_city(cityid))


@bp.route('/order/', methods = ['POST', 'GET'])
def order():

    tour_id = request.args.get('tour_id')
    # is this a new order?
    if 'order_id'not in session:
        session['order_id'] = 1 # arbitry, we could set either order 1 or order 2
    
    #retrieve correct order object
    order = get_order(session['order_id'])
    
    # are we adding an item? - will be implemented later with DB
    if tour_id:
        print('user requested to add tour id = {}'.format(tour_id))

    return render_template('order.html', order = order, totalprice = order.total_cost)


@bp.route('/deleteorder/')
def deleteorder():
    if 'order_id' in session:
        del session['order_id']
    return render_template('index.html')

@bp.route('/deleteorderitem/', methods = ['POST'])
def deleteorderitem():
    print('User wants to delete tour with id={}'.format(request.form['id']))
    return render_template('index.html')


@bp.route('/checkout/', methods = ['POST', 'GET'])
def checkout():
    form = CheckoutForm() 
    if 'order_id' in session:
        
        #retrieve correct order object
        order = get_order(session['order_id'])
       
        if form.validate_on_submit():
            order.status = True
            order.firstname = form.firstname.data
            order.surname = form.surname.data
            order.email = form.email.data
            order.phone = form.phone.data
            print(order)
            flash('Thank you for your information')

    return render_template('checkout.html', form = form)


@bp.route("/item/<int:id>")
def item_detail(id):
    item = {
        "title": "Sunset Photo",
        "image": "sunset.jpg",
        "author": "Ankush Kumar",
        "price": 19.99,
        "views": 120,
        "downloads": 45,
        "tags": ["nature", "sunset", "photography"],
        "featured_in": ["Gallery A", "Summer Collection"],
        "location": "QUT Gardens Point Campus, Brisbane QLD, Australia",
        "published": "2 weeks ago",
        "camera": "Nikon, D5600",
        "license": "Free to use under the Unsplash License"
    }

    # 👇 make sure the filename matches your template file
    return render_template("item_detail.html", item=item)