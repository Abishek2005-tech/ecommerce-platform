from flask import Flask, render_template, request, redirect, url_for, session, flash, make_response
from flask_mysqldb import MySQL
from flask_bcrypt import Bcrypt
from functools import wraps
import yaml
import uuid
from fpdf import FPDF
from datetime import datetime

app = Flask(__name__)
bcrypt = Bcrypt(app)

# Configure DB
db_config = yaml.safe_load(open('db.yaml'))
app.config['MYSQL_HOST'] = db_config['mysql_host']
app.config['MYSQL_USER'] = db_config['mysql_user']
app.config['MYSQL_PASSWORD'] = db_config['mysql_password']
app.config['MYSQL_DB'] = db_config['mysql_db']
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'
app.config['SECRET_KEY'] = 'ethrift_secret_key' 

mysql = MySQL(app)

# --- DECORATORS ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('is_admin'):
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# --- GENERAL & AUTH ROUTES ---
@app.route('/')
def index():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM products ORDER BY rating DESC LIMIT 6")
    products = cur.fetchall()
    cur.close()
    return render_template('index.html', products=products)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO users(username, email, password) VALUES(%s, %s, %s)", (username, email, hashed_password))
        mysql.connection.commit()
        cur.close()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('auth/signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password_candidate = request.form['password']
        
        cur = mysql.connection.cursor()
        result = cur.execute("SELECT * FROM users WHERE email = %s", [email])
        
        if result > 0:
            user = cur.fetchone()
            if bcrypt.check_password_hash(user['password'], password_candidate):
                session['logged_in'] = True
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['is_admin'] = user['is_admin']
                flash('You are now logged in.', 'success')
                return redirect(url_for('index'))
            else:
                flash('Invalid password.', 'danger')
        else:
            flash('Email not found.', 'danger')
        cur.close()
    return render_template('auth/login.html')

@app.route('/logout')
@login_required
def logout():
    session.clear()
    flash('You are now logged out.', 'success')
    return redirect(url_for('login'))

# --- STORE ROUTES ---
@app.route('/category/<string:category_name>')
def dress_category(category_name):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM products WHERE category = %s", [category_name])
    products = cur.fetchall()
    cur.close()
    return render_template('index.html', products=products, category=category_name)

@app.route('/product/<int:product_id>')
def product_details(product_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM products WHERE id = %s", [product_id])
    product = cur.fetchone()
    cur.close()
    return render_template('store/product_details.html', product=product)

@app.route('/cart')
@login_required
def cart():
    user_id = session['user_id']
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT p.id, p.name, p.price, p.image_url, c.quantity
        FROM cart c
        JOIN products p ON c.product_id = p.id
        WHERE c.user_id = %s
    """, [user_id])
    cart_items = cur.fetchall()
    
    total_price = sum(item['price'] * item['quantity'] for item in cart_items)
    cur.close()
    return render_template('store/cart.html', cart_items=cart_items, total_price=total_price)

@app.route('/add_to_cart/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    user_id = session['user_id']
    cur = mysql.connection.cursor()
    # Check if item is already in cart
    cur.execute("SELECT * FROM cart WHERE user_id = %s AND product_id = %s", (user_id, product_id))
    item = cur.fetchone()
    if item:
        # Increase quantity
        cur.execute("UPDATE cart SET quantity = quantity + 1 WHERE id = %s", [item['id']])
    else:
        # Add new item
        cur.execute("INSERT INTO cart(user_id, product_id, quantity) VALUES(%s, %s, 1)", (user_id, product_id))
    mysql.connection.commit()
    cur.close()
    flash('Item added to cart!', 'success')
    return redirect(url_for('cart'))

@app.route('/remove_from_cart/<int:product_id>', methods=['POST'])
@login_required
def remove_from_cart(product_id):
    user_id = session['user_id']
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM cart WHERE user_id = %s AND product_id = %s", (user_id, product_id))
    mysql.connection.commit()
    cur.close()
    flash('Item removed from cart.', 'success')
    return redirect(url_for('cart'))

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    user_id = session['user_id']
    if request.method == 'POST':
        payment_method = request.form['payment_method']
        
        cur = mysql.connection.cursor()
        cur.execute("""
            SELECT p.price, c.quantity 
            FROM cart c JOIN products p ON c.product_id = p.id 
            WHERE c.user_id = %s
        """, [user_id])
        cart_items = cur.fetchall()
        
        if not cart_items:
            flash('Your cart is empty.', 'danger')
            return redirect(url_for('cart'))
            
        total_amount = sum(item['price'] * item['quantity'] for item in cart_items)
        transaction_id = str(uuid.uuid4())
        
        # Create order
        cur.execute("INSERT INTO orders(user_id, total_amount, payment_method, transaction_id) VALUES (%s, %s, %s, %s)",
                    (user_id, total_amount, payment_method, transaction_id))
        order_id = cur.lastrowid
        
        # Add items to order_items and clear cart
        cur.execute("SELECT product_id, quantity FROM cart WHERE user_id = %s", [user_id])
        items_to_move = cur.fetchall()
        for item in items_to_move:
            cur.execute("SELECT price FROM products WHERE id = %s", [item['product_id']])
            product = cur.fetchone()
            cur.execute("INSERT INTO order_items(order_id, product_id, quantity, price) VALUES (%s, %s, %s, %s)",
                        (order_id, item['product_id'], item['quantity'], product['price']))

        cur.execute("DELETE FROM cart WHERE user_id = %s", [user_id])
        mysql.connection.commit()
        cur.close()
        
        return redirect(url_for('success', order_id=order_id))
        
    return render_template('store/checkout.html')

@app.route('/success/<int:order_id>')
@login_required
def success(order_id):
    return render_template('store/success.html', order_id=order_id)

@app.route('/orders')
@login_required
def your_orders():
    user_id = session['user_id']
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM orders WHERE user_id = %s ORDER BY order_date DESC", [user_id])
    orders = cur.fetchall()
    cur.close()
    return render_template('store/orders.html', orders=orders)

@app.route('/download_bill/<int:order_id>')
@login_required
def download_bill(order_id):
    user_id = session['user_id']
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM orders WHERE id = %s AND user_id = %s", (order_id, user_id))
    order = cur.fetchone()
    
    if not order:
        return "Order not found", 404
        
    cur.execute("""
        SELECT p.name, oi.quantity, oi.price 
        FROM order_items oi JOIN products p ON oi.product_id = p.id
        WHERE oi.order_id = %s
    """, [order_id])
    items = cur.fetchall()
    cur.close()

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 24)
    pdf.cell(200, 20, txt="E THRIFT - Invoice", ln=1, align='C')
    
    pdf.set_font("Arial", '', 12)
    pdf.cell(200, 10, txt=f"Order ID: {order['id']}", ln=1)
    pdf.cell(200, 10, txt=f"Date: {order['order_date'].strftime('%d %B %Y')}", ln=1)
    pdf.cell(200, 10, txt=f"Transaction ID: {order['transaction_id']}", ln=1)
    pdf.cell(200, 10, txt="", ln=1) # Spacer

    # Table Header
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(100, 10, 'Item', 1)
    pdf.cell(30, 10, 'Quantity', 1)
    pdf.cell(30, 10, 'Price', 1)
    pdf.cell(30, 10, 'Total', 1, 1)

    # Table Rows
    pdf.set_font("Arial", '', 12)
    for item in items:
        pdf.cell(100, 10, item['name'], 1)
        pdf.cell(30, 10, str(item['quantity']), 1)
        pdf.cell(30, 10, f"Rs. {item['price']:.2f}", 1)
        pdf.cell(30, 10, f"Rs. {item['price'] * item['quantity']:.2f}", 1, 1)
    
    # Grand Total
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(160, 10, 'Grand Total:', 0, align='R')
    pdf.cell(30, 10, f"Rs. {order['total_amount']:.2f}", 1, 1)
    
    response = make_response(pdf.output(dest='S').encode('latin-1'))
    response.headers.set('Content-Disposition', 'attachment', filename=f'bill_{order_id}.pdf')
    response.headers.set('Content-Type', 'application/pdf')
    return response

# --- ADMIN ROUTES ---
@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM products ORDER BY id DESC")
    products = cur.fetchall()
    cur.close()
    return render_template('admin/admin_dashboard.html', products=products)

@app.route('/admin/add_product', methods=['GET', 'POST'])
@login_required
@admin_required
def add_product():
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        price = request.form['price']
        category = request.form['category']
        size = request.form['size']
        image_url = request.form['image_url']
        stock = request.form['stock']
        
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO products(name, description, price, category, size, image_url, stock) VALUES(%s, %s, %s, %s, %s, %s, %s)",
                    (name, description, price, category, size, image_url, stock))
        mysql.connection.commit()
        cur.close()
        flash('Product added successfully!', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('admin/add_product.html')

@app.route('/admin/delete_product/<int:product_id>', methods=['POST'])
@login_required
@admin_required
def delete_product(product_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM products WHERE id = %s", [product_id])
    mysql.connection.commit()
    cur.close()
    flash('Product deleted successfully.', 'success')
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(debug=True)