from flask import Flask, render_template, request, session, redirect
import sqlite3

def get_db():
    conn = sqlite3.connect('database.db')
    return conn

app = Flask(__name__)
app.secret_key='shopping123'

cart = []

def create_table():

    connection = sqlite3.connect('database.db')
    cursor = connection.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS products(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        price TEXT
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS orders(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        price TEXT,
        status TEXT,
        location TEXT
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT,
        role TEXT

    )

    ''')

    cursor.execute('''
    SELECT id,name,price,status
    FROM orders
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS orders(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        price TEXT,
        status TEXT,
        location TEXT
    )
    ''')

    connection.commit()
    connection.close()

create_table()

 
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/buyer')
def buyer():

    if not session.get(
        'logged_in'
    ):
        return redirect(
            '/login'
        )

    connection = sqlite3.connect('database.db')

    cursor = connection.cursor()

    cursor.execute(
        "SELECT name, price FROM products"
    )

    products = cursor.fetchall()

    connection.close()

    return render_template(
        'buyer.html',
        products=products
    )

@app.route('/seller', methods=['GET','POST'])
def seller():

    if not session.get(
        'logged_in'
    ):
        return redirect(
            '/login'
        )

    if request.method == 'POST':

        name = request.form['name']

        price = request.form['price']

        connection = sqlite3.connect(
            'database.db'
        )

        cursor = connection.cursor()

        cursor.execute(
        "INSERT INTO products(name,price) VALUES(?,?)",
        (name,price)
        )

        connection.commit()

        connection.close()

        return redirect('/seller')

    return render_template('seller.html')

@app.route('/courier')
def courier():

    
    if not session.get('logged_in'):
        return redirect('/login')

    
    conn = get_db()
    cursor = conn.cursor()

    
    cursor.execute("""
        SELECT id, name, price, status, location
        FROM orders
        WHERE status != 'Delivered'
    """)

    orders = cursor.fetchall()

    
    return render_template('courier.html', orders=orders)

def add_to_cart(name, price):

    cart.append(
        {
            "name":name,
            "price":price
        }
    )

    return redirect('/buyer')


@app.route('/cart')
def view_cart():

    return render_template(
        'cart.html',
        cart=cart
    )

@app.route('/place_order', methods=['POST'])
def place_order():

    conn = get_db()

    name = request.form['buyer_name']
    location = request.form['location']

    cursor = conn.cursor()
    cart_items = cart
    total_price = 0

    for item in cart:
        total_price += int(item['price'])

    cursor.execute("""
    INSERT INTO orders(name, price, status, location)
    VALUES (?, ?, ?, ?)
    """, (name, total_price, "Pending", location))

    conn.commit()

    return redirect('/buyer')

@app.route('/orders')
def orders():

    connection = sqlite3.connect(
        'database.db'
    )

    cursor = connection.cursor()

    cursor.execute(
    '''
    SELECT name,price,status
    FROM orders
    '''
    )

    orders=cursor.fetchall()

    connection.close()

    return render_template(
    'orders.html',
    orders=orders
    )
@app.route('/seller_orders')
def seller_orders():

    connection = sqlite3.connect(
        'database.db'
    )

    cursor = connection.cursor()

    cursor.execute(
    '''
    SELECT id,name,price,status
    FROM orders
    '''
    )

    orders=cursor.fetchall()

    connection.close()

    return render_template(
    'seller_orders.html',
    orders=orders
    )


@app.route('/confirm_order/<int:id>')
def confirm_order(id):

    connection=sqlite3.connect(
    'database.db'
    )

    cursor=connection.cursor()

    cursor.execute(
    '''
    UPDATE orders

    SET status=?

    WHERE id=?
    ''',

    (
    'Seller confirmed',
    id
    )
    )

    connection.commit()

    connection.close()

    return redirect(
    '/seller_orders'
    )

@app.route('/courier_orders')
def courier_orders():

    connection = sqlite3.connect('database.db')
    cursor = connection.cursor()

    cursor.execute('''
    SELECT id,name,price,status
    FROM orders
    ''')

    orders = cursor.fetchall()

    connection.close()

    return render_template('courier_orders.html', orders=orders)

@app.route('/deliver/<int:id>')
def deliver(id):

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE orders
    SET status = 'On Delivery'
    WHERE id = ?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect('/courier')

@app.route('/delivered/<int:id>')
def delivered(id):

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE orders
    SET status = 'Delivered'
    WHERE id = ?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect('/courier')

@app.route('/checkout')
def checkout():

    return render_template(
        'checkout.html'
    )


@app.route('/payment_success')
def payment_success():

    return redirect(
        '/place_order'
    )

@app.route('/register', methods=['GET','POST'])
def register():

    if request.method=='POST':

        username=request.form['username']
        password=request.form['password']
        role=request.form['role']

        connection=sqlite3.connect(
        'database.db'
        )

        cursor=connection.cursor()

        cursor.execute(
        '''
        INSERT INTO users
        (username,password,role)

        VALUES(?,?,?)
        ''',

        (
        username,
        password,
        role
        )
        )

        connection.commit()

        connection.close()

        return redirect('/login')

    return render_template(
    'register.html'
    )


@app.route('/login', methods=['GET','POST'])
def login():

    message = ""   # ✅ ALWAYS defined first

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        connection = sqlite3.connect('database.db')
        cursor = connection.cursor()

        cursor.execute('''
        SELECT role FROM users
        WHERE username=? AND password=?
        ''', (username, password))

        user = cursor.fetchone()

        connection.close()

        if user:

            session['logged_in'] = True
            session['role'] = user[0]

            if user[0] == "buyer":
                return redirect('/buyer')

            elif user[0] == "seller":
                return redirect('/seller')

            elif user[0] == "courier":
                return redirect('/courier')

        else:
            message = "❌ Incorrect username or password"

    return render_template('login.html', message=message)

@app.route('/remove_cart/<int:index>')
def remove_cart(index):

    cart.pop(index)

    return redirect('/cart')

@app.route('/clear_cart')
def clear_cart():

    cart.clear()

    return redirect('/cart')

@app.route('/logout')
def logout():

    session.clear()

    return redirect(
    '/login'
    )
cart = []

@app.route('/add_to_cart/<name>/<price>')
def add_to_cart(name, price):

    cart.append({
        "name": name,
        "price": price
    })

    return redirect('/buyer')

import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
