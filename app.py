from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime, date

app = Flask(__name__)
app.secret_key = 'canteen_secret'  # Needed for flash messages


products = []
orders = []

@app.route('/')
def login_page():
    return render_template('login.html')

@app.route('/login_user', methods=['POST'])
def login_user():
    username = request.form['username']
    password = request.form['password']


    if username == "admin" and password == "1234":
        return redirect(url_for('staff_dashboard'))
    else:
        flash("Invalid username or password")
        return redirect(url_for('login_page'))

@app.route('/staff/dashboard')
def staff_dashboard():
    today = date.today()

    daily_profit = sum(
        (o['total_price'] - (o['cost'] * o['quantity'])) for o in orders if o['date'] == today
    )
    monthly_profit = sum(
        (o['total_price'] - (o['cost'] * o['quantity'])) for o in orders if o['date'].month == today.month
    )

    return render_template(
        'staff_dashboard.html',
        user={'username': 'Staff'},
        products=products,
        orders=[o for o in orders if o['date'] == today],
        daily_profit=round(daily_profit, 2),
        monthly_profit=round(monthly_profit, 2)
    )

@app.route('/add_product', methods=['POST'])
def add_product():
    name = request.form['name']
    price = float(request.form['price'])
    cost = float(request.form['cost'])
    stock = int(request.form['stock'])

    products.append({
        'name': name,
        'price': price,
        'cost': cost,
        'stock': stock
    })
    return redirect(url_for('staff_dashboard'))

@app.route('/add_order', methods=['POST'])
def add_order():
    product_name = request.form['product_name']
    quantity = int(request.form['quantity'])

    product = next((p for p in products if p['name'] == product_name), None)
    if product and product['stock'] >= quantity:
        total_price = product['price'] * quantity
        order = {
            'id': len(orders) + 1,
            'product_name': product_name,
            'quantity': quantity,
            'total_price': total_price,
            'cost': product['cost'],
            'order_time': datetime.now(),
            'date': date.today()
        }
        orders.append(order)
        product['stock'] -= quantity
    return redirect(url_for('staff_dashboard'))

@app.route('/logout_user')
def logout_user():
    return redirect(url_for('login_page'))

if __name__ == '__main__':
    app.run(debug=True)
