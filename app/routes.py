from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, session
from .forms import RegistrationForm, LoginForm, CheckoutForm
from .models import User, Product, Order, OrderItem
from . import db
from flask_login import login_user, logout_user, login_required, current_user

main = Blueprint('main', __name__)

# ---------------------------
# Home
# ---------------------------
@main.route('/')
def home():
    if current_user.is_authenticated:
        products = Product.query.all()  # Show products only to logged-in users
        return render_template('home.html', products=products)
    return render_template('home.html', products=None)  # No products for logged-out users


# ---------------------------
# Signup / Login / Logout
# ---------------------------
@main.route('/signup', methods=['GET','POST'])
def signup():
    form = RegistrationForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash("Email already registered.", "danger")
            return redirect(url_for('main.signup'))
        user = User(username=form.username.data, email=form.email.data, password=form.password.data)
        db.session.add(user)
        db.session.commit()
        flash("Account created! Please log in.", "success")
        return redirect(url_for('main.login'))
    return render_template('signup.html', form=form)

@main.route('/login', methods=['GET','POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash("Logged in successfully!", "success")
            return redirect(url_for('main.home'))
        flash("Invalid credentials.", "danger")
    return render_template('login.html', form=form)

@main.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Logged out.", "info")
    return redirect(url_for('main.home'))

# ---------------------------
# Products & Search API
# ---------------------------
@main.route('/products')
def products():
    query = request.args.get('q', '')
    if query:
        products = Product.query.filter(
            Product.name.ilike(f'%{query}%') |
            Product.description.ilike(f'%{query}%')
        ).all()
    else:
        products = Product.query.all()
    return render_template('products.html', products=products)

@main.route('/api/products')
def api_products():
    query = request.args.get('q','')
    if query:
        products = Product.query.filter(
            Product.name.ilike(f'%{query}%') |
            Product.description.ilike(f'%{query}%')
        ).all()
    else:
        products = Product.query.all()
    return jsonify([{"id":p.id,"name":p.name,"description":p.description,"price":p.price} for p in products])

# ---------------------------
# AJAX Cart
# ---------------------------
@main.route('/cart/ajax/add/<int:pid>', methods=['POST'])
@login_required
def ajax_add(pid):
    product = Product.query.get_or_404(pid)
    cart = session.get('cart', {})
    if str(pid) in cart:
        cart[str(pid)]['quantity'] += 1
    else:
        cart[str(pid)] = {'name':product.name,'price':product.price,'quantity':1}
    session['cart'] = cart
    total = sum(item['price']*item['quantity'] for item in cart.values())
    return jsonify({'cart':cart,'total':total})

@main.route('/cart/ajax/increase/<int:pid>', methods=['POST'])
@login_required
def ajax_increase(pid):
    cart = session.get('cart',{})
    if str(pid) in cart:
        cart[str(pid)]['quantity'] += 1
    session['cart'] = cart
    total = sum(item['price']*item['quantity'] for item in cart.values())
    return jsonify({'cart':cart,'total':total})

@main.route('/cart/ajax/decrease/<int:pid>', methods=['POST'])
@login_required
def ajax_decrease(pid):
    cart = session.get('cart',{})
    if str(pid) in cart:
        if cart[str(pid)]['quantity']>1:
            cart[str(pid)]['quantity'] -=1
        else:
            cart.pop(str(pid))
    session['cart'] = cart
    total = sum(item['price']*item['quantity'] for item in cart.values())
    return jsonify({'cart':cart,'total':total})

@main.route('/cart/ajax/remove/<int:pid>', methods=['POST'])
@login_required
def ajax_remove(pid):
    cart = session.get('cart',{})
    if str(pid) in cart:
        cart.pop(str(pid))
    session['cart'] = cart
    total = sum(item['price']*item['quantity'] for item in cart.values())
    return jsonify({'cart':cart,'total':total})

@main.route('/cart/ajax/view')
@login_required
def ajax_view():
    cart = session.get('cart',{})
    total = sum(item['price']*item['quantity'] for item in cart.values())
    return jsonify({'cart':cart,'total':total})

# ---------------------------
# Checkout (Form-based)
# ---------------------------
@main.route('/checkout', methods=['GET','POST'])
@login_required
def checkout():
    cart = session.get('cart', {})
    if not cart:
        flash("Your cart is empty.", "info")
        return redirect(url_for('main.products'))

    total = sum(item['price']*item['quantity'] for item in cart.values())
    form = CheckoutForm()

    if form.validate_on_submit():
        new_order = Order(
            user_id=current_user.id,
            customer_name=form.name.data,
            email=form.email.data,
            address=f"{form.address.data} - {form.city.data}",
            total_amount=total
        )
        db.session.add(new_order)
        db.session.commit()

        for item in cart.values():
            order_item = OrderItem(
                order_id=new_order.id,
                product_name=item['name'],
                price=item['price'],
                quantity=item['quantity']
            )
            db.session.add(order_item)
        db.session.commit()

        session.pop('cart', None)
        flash(f"Order #{new_order.id} placed successfully!", "success")
        return redirect(url_for('main.orders'))

    return render_template('checkout.html', form=form, cart=cart, total=total)

# ---------------------------
# Orders page
# ---------------------------
@main.route('/orders')
@login_required
def orders():
    user_orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template('orders.html', orders=user_orders)
