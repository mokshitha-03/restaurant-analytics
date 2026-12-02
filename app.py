import os
from flask import Flask, render_template_string, request, redirect
import mysql.connector
from getpass import getpass
from decimal import Decimal, InvalidOperation
from secrets import token_urlsafe

app = Flask(__name__)

password = None
form_token = token_urlsafe(32)


# DATABASE CONNECTION

def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "restaurant_app"),
        password=os.getenv("DB_PASSWORD", password),
        database=os.getenv("DB_NAME", "restaurant_analytics")
    )


# EXECUTE SELECT QUERIES

def query(sql, params=()):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(sql, params)
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# EXECUTE INSERT AND UPDATE QUERIES

def execute(sql, params=()):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(sql, params)
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


# CURRENCY FORMAT

@app.template_filter("money")
def money(value):
    return "₹{:,.2f}".format(value or 0)


# FRONTEND HTML AND CSS

PAGE = """
<!DOCTYPE html>
<html lang="en">

<head>

<meta charset="UTF-8">
<meta name="viewport"
content="width=device-width, initial-scale=1">

<title>Restaurant Analytics</title>

<style>

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #f1f5f9;
    color: #18312c;
}

header {
    background: #163b35;
    color: white;
    padding: 25px 5%;
}

header h1 {
    margin: 0 0 8px;
    font-size: 26px;
}

header p {
    color: #c6dfd7;
}

nav {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-top: 20px;
}

nav a {
    color: white;
    text-decoration: none;
    background: #28564c;
    padding: 12px 18px;
    border-radius: 7px;
}

nav a:hover, nav a.active {
    background: #e4f3ea;
    color: #163b35;
}

main {
    max-width: 1400px;
    margin: auto;
    padding: 25px;
}

h2 {
    margin-bottom: 10px;
}

.muted {
    color: #64748b;
}

.cards {
    display: grid;
    grid-template-columns:
        repeat(auto-fit, minmax(155px, 1fr));
    gap: 15px;
    margin: 25px 0;
}

.card, .panel {
    background: white;
    border-radius: 12px;
    padding: 22px;
    border: 1px solid #e1e8e5;
    box-shadow: 0 3px 8px #00000008;
}

.card span {
    color: #64748b;
    font-size: 14px;
}

.card strong {
    display: block;
    font-size: 27px;
    margin-top: 12px;
}

.panels {
    display: grid;
    grid-template-columns:
        repeat(auto-fit, minmax(min(100%, 420px), 1fr));
    gap: 18px;
}

.panel {
    margin-bottom: 20px;
    overflow-x: auto;
}

.panel h3 {
    margin-top: 0;
}

.bar-row {
    margin: 15px 0;
}

.bar-label {
    display: flex;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 7px;
    font-size: 14px;
}

progress {
    width: 100%;
    height: 15px;
    accent-color: #25876e;
}

table {
    width: 100%;
    border-collapse: collapse;
}

th {
    background: #163b35;
    color: white;
    padding: 13px;
    text-align: left;
}

td {
    padding: 13px;
    border-bottom: 1px solid #e5e7eb;
}

tr:hover td {
    background: #f0f8f4;
}

input, select {
    padding: 11px;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    font-size: 15px;
    width: 100%;
    margin: 8px 0 15px;
}

input[type=number] {
    max-width: 120px;
}

button {
    background: #163b35;
    color: white;
    border: none;
    padding: 13px 25px;
    border-radius: 7px;
    cursor: pointer;
    font-size: 16px;
}

button:hover {
    background: #25876e;
}

.Completed {
    color: #15803d;
    font-weight: bold;
}

.Pending {
    color: #a16207;
    font-weight: bold;
}

.Cancelled {
    color: #dc2626;
    font-weight: bold;
}

.error {
    background: #fee2e2;
    color: #b91c1c;
    padding: 15px;
    border-radius: 8px;
    margin-bottom: 20px;
}

footer {
    text-align: center;
    padding: 20px;
    color: #64748b;
}

</style>

</head>

<body>

<header>

<h1>Restaurant Orders and Menu Performance Analytics</h1>

<p>DBMS Micro Project | Live MySQL Data</p>

<nav>

<a href="/"
class="{{ 'active' if page == 'dashboard' else '' }}">
Dashboard
</a>

<a href="/menu"
class="{{ 'active' if page == 'menu' else '' }}">
Restaurant Menu
</a>

<a href="/orders"
class="{{ 'active' if page == 'orders' else '' }}">
Order History
</a>

<a href="/place_order"
class="{{ 'active' if page == 'place_order' else '' }}">
Place Order
</a>

<a href="/customers"
class="{{ 'active' if page == 'customers' else '' }}">
Customers
</a>

</nav>

</header>

<main>

{% if error %}

<div class="error">
    {{ error }}
</div>

{% endif %}


<!-- DASHBOARD PAGE -->

{% if page == 'dashboard' %}

<h2>Sales Overview</h2>

<p class="muted">
Revenue and units sold include completed orders only.
</p>

<div class="cards">

{% for label, value in cards %}

<div class="card">

<span>{{ label }}</span>

<strong>{{ value }}</strong>

</div>

{% endfor %}

</div>

<div class="panels">

<section class="panel">

<h3>Daily Sales Revenue</h3>

{% for row in daily %}

<div class="bar-row">

<div class="bar-label">

<span>
{{ row.sales_date }} -
{{ row.total_orders }} orders
</span>

<strong>
{{ row.total_revenue | money }}
</strong>

</div>

<progress
value="{{ row.total_revenue }}"
max="{{ max_daily }}">
</progress>

</div>

{% else %}

<p>No sales available.</p>

{% endfor %}

</section>


<section class="panel">

<h3>Best-Selling Menu Items</h3>

{% for row in performance %}

<div class="bar-row">

<div class="bar-label">

<span>{{ row.item_name }}</span>

<strong>{{ row.units_sold }} sold</strong>

</div>

<progress
value="{{ row.units_sold }}"
max="{{ max_units }}">
</progress>

</div>

{% endfor %}

</section>


<section class="panel">

<h3>Revenue by Category</h3>

{% for row in categories %}

<div class="bar-row">

<div class="bar-label">

<span>{{ row.category_name }}</span>

<strong>
{{ row.category_revenue | money }}
</strong>

</div>

<progress
value="{{ row.category_revenue }}"
max="{{ max_category }}">
</progress>

</div>

{% endfor %}

</section>


<section class="panel">

<h3>Never-Sold Menu Items</h3>

{% for row in unsold %}

<p>{{ row.item_name }}</p>

{% else %}

<p>All menu items have been sold.</p>

{% endfor %}

</section>

</div>


<section class="panel">

<h3>Menu Performance Report</h3>

<table>

<tr>
<th>Menu Item</th>
<th>Category</th>
<th>Units Sold</th>
<th>Revenue</th>
</tr>

{% for row in performance %}

<tr>

<td>{{ row.item_name }}</td>

<td>{{ row.category_name }}</td>

<td>{{ row.units_sold }}</td>

<td>{{ row.revenue | money }}</td>

</tr>

{% endfor %}

</table>

</section>


<!-- RESTAURANT MENU PAGE -->

{% elif page == 'menu' %}

<h2>Restaurant Menu</h2>

<section class="panel">

<table>

<tr>
<th>ID</th>
<th>Food Item</th>
<th>Category</th>
<th>Price</th>
</tr>

{% for row in rows %}

<tr>

<td>{{ row.item_id }}</td>

<td>{{ row.item_name }}</td>

<td>{{ row.category_name }}</td>

<td>{{ row.price | money }}</td>

</tr>

{% endfor %}

</table>

</section>


<section class="panel">

<h3>Add New Menu Item</h3>

<form method="POST">

<input type="hidden"
name="token" value="{{ token }}">

<label>Food Name</label>

<input type="text"
name="item_name"
maxlength="100"
required>

<label>Category</label>

<select name="category_id" required>

{% for category in categories %}

<option value="{{ category.category_id }}">

{{ category.category_name }}

</option>

{% endfor %}

</select>

<label>Price in Rupees</label>

<br>

<input type="number"
name="price"
min="0.01"
max="99999999.99"
step="0.01"
required>

<br>

<button type="submit">
Add Menu Item
</button>

</form>

</section>


<!-- ORDER HISTORY PAGE -->

{% elif page == 'orders' %}

<h2>Order History</h2>

<section class="panel">

<table>

<tr>
<th>Order ID</th>
<th>Customer</th>
<th>Order Date</th>
<th>Status</th>
<th>Order Amount</th>
</tr>

{% for row in rows %}

<tr>

<td>{{ row.order_id }}</td>

<td>{{ row.customer_name }}</td>

<td>{{ row.order_date }}</td>

<td class="{{ row.status }}">
{{ row.status }}
</td>

<td>{{ row.order_total | money }}</td>

</tr>

{% endfor %}

</table>

</section>


<!-- PLACE ORDER PAGE -->

{% elif page == 'place_order' %}

<h2>Place New Order</h2>

<p class="muted">
Select the customer, menu items and quantities.
</p>

<section class="panel">

<form method="POST">

<input type="hidden"
name="token" value="{{ token }}">

<label>Select Customer</label>

<select name="customer_id" required>

{% for customer in customers %}

<option value="{{ customer.customer_id }}">

{{ customer.customer_name }}

</option>

{% endfor %}

</select>

<h3>Select Food Items</h3>

<table>

<tr>
<th>Menu Item</th>
<th>Price</th>
<th>Quantity</th>
</tr>

{% for item in menu_items %}

<tr>

<td>{{ item.item_name }}</td>

<td>{{ item.price | money }}</td>

<td>

<input type="number"
name="qty_{{ item.item_id }}"
class="quantity"
data-price="{{ item.price }}"
min="0"
max="100"
value="0"
oninput="calculateTotal()">

</td>

</tr>

{% endfor %}

</table>

<br>

<h3>
Order Total:
<span id="orderTotal">₹0.00</span>
</h3>

<label>Payment Method</label>

<select name="method" required>

<option value="Cash">Cash</option>

<option value="UPI">UPI</option>

<option value="Card">Card</option>

</select>

<p class="muted">
Demo only. Submitting records the order
as completed and paid.
No real payment is processed.
</p>

<button type="submit">

Place Order

</button>

</form>

</section>


<!-- CUSTOMERS PAGE -->

{% elif page == 'customers' %}

<h2>Customer Management</h2>

<section class="panel">

<h3>Add New Customer</h3>

<form method="POST">

<input type="hidden"
name="token" value="{{ token }}">

<label>Customer Name</label>

<input type="text"
name="customer_name"
maxlength="100"
required>

<label>Phone Number</label>

<input type="tel"
name="phone"
maxlength="15">

<label>Email Address</label>

<input type="email"
name="email"
maxlength="100">

<button type="submit">

Add Customer

</button>

</form>

</section>

<section class="panel">

<h3>Registered Customers</h3>

<table>

<tr>
<th>Customer ID</th>
<th>Name</th>
<th>Phone</th>
<th>Email</th>
</tr>

{% for row in rows %}

<tr>

<td>{{ row.customer_id }}</td>

<td>{{ row.customer_name }}</td>

<td>{{ row.phone or '-' }}</td>

<td>{{ row.email or '-' }}</td>

</tr>

{% endfor %}

</table>

</section>

{% endif %}

</main>

<footer>

Restaurant Analytics |
Python Flask + MySQL | DBMS Micro Project

</footer>


<script>

function calculateTotal() {

    let total = 0;

    document.querySelectorAll(".quantity")
    .forEach(function(input) {

        let quantity = Number(input.value) || 0;

        let price = Number(input.dataset.price);

        total += quantity * price;

    });

    document.getElementById("orderTotal")
    .textContent = "₹" + total.toFixed(2);

}

</script>

</body>

</html>

"""


# DASHBOARD BACKEND

@app.route("/")
def dashboard():

    summary = query("""
        SELECT

        (SELECT COUNT(*) FROM orders)
        AS total_orders,

        (SELECT COUNT(*) FROM customers)
        AS customers,

        (SELECT COUNT(*) FROM menu_items)
        AS menu_items,

        (SELECT COUNT(*) FROM orders
        WHERE status = 'Completed')
        AS completed_orders,

        (SELECT COALESCE(SUM(revenue), 0)
        FROM menu_performance)
        AS revenue

    """)[0]

    completed = summary["completed_orders"]

    average = (
        summary["revenue"] / completed
        if completed else 0
    )

    cards = [

        ("Total Revenue",
         money(summary["revenue"])),

        ("Total Orders",
         summary["total_orders"]),

        ("Customers",
         summary["customers"]),

        ("Menu Items",
         summary["menu_items"]),

        ("Completed Orders",
         completed),

        ("Average Order Value",
         money(average))

    ]

    daily = query("""
        SELECT *
        FROM daily_sales
        ORDER BY sales_date
    """)

    performance = query("""
        SELECT *
        FROM menu_performance
        ORDER BY units_sold DESC, item_id
    """)

    categories = query("""
        SELECT category_name,
        SUM(revenue) AS category_revenue
        FROM menu_performance
        GROUP BY category_name
        ORDER BY category_revenue DESC
    """)

    unsold = query("""
        SELECT item_name
        FROM menu_performance
        WHERE units_sold = 0
    """)

    return render_template_string(
        PAGE,
        page="dashboard",
        cards=cards,
        daily=daily,
        performance=performance,
        categories=categories,
        unsold=unsold,
        max_daily=max(
            [r["total_revenue"] for r in daily]
            + [1]
        ),
        max_units=max(
            [r["units_sold"] for r in performance]
            + [1]
        ),
        max_category=max(
            [r["category_revenue"] for r in categories]
            + [1]
        )
    )


# RESTAURANT MENU BACKEND

@app.route("/menu", methods=["GET", "POST"])
def menu():

    error = ""

    categories = query("""
        SELECT *
        FROM categories
        ORDER BY category_name
    """)

    if request.method == "POST":

        if request.form.get("token") != form_token:
            return "Invalid request", 400

        try:

            name = request.form["item_name"].strip()

            category = int(
                request.form["category_id"]
            )

            price = Decimal(request.form["price"])

            if not name or len(name) > 100:
                raise ValueError("Invalid food name.")

            if category not in [
                c["category_id"] for c in categories
            ]:
                raise ValueError("Invalid category.")

            if (
                not price.is_finite()
                or price <= 0
                or price > Decimal("99999999.99")
                or price != price.quantize(
                    Decimal("0.01")
                )
            ):
                raise ValueError("Invalid price.")

            execute("""
                INSERT INTO menu_items
                (category_id, item_name, price)
                VALUES (%s, %s, %s)
            """, (category, name, price))

            return redirect("/menu")

        except (ValueError, InvalidOperation):
            error = "Enter a valid food name and price."

        except mysql.connector.Error as e:
            print(e)
            error = "Unable to add menu item."

    rows = query("""
        SELECT
        m.item_id,
        m.item_name,
        c.category_name,
        m.price

        FROM menu_items m

        JOIN categories c
        ON m.category_id = c.category_id

        ORDER BY m.item_id
    """)

    return render_template_string(
        PAGE,
        page="menu",
        rows=rows,
        categories=categories,
        error=error,
        token=form_token
    )


# ORDER HISTORY BACKEND

@app.route("/orders")
def orders():

    rows = query("""
        SELECT
        o.order_id,
        c.customer_name,
        o.order_date,
        o.status,

        COALESCE(
            SUM(oi.quantity * oi.unit_price),
            0
        ) AS order_total

        FROM orders o

        JOIN customers c
        ON o.customer_id = c.customer_id

        LEFT JOIN order_items oi
        ON o.order_id = oi.order_id

        GROUP BY
        o.order_id,
        c.customer_name,
        o.order_date,
        o.status

        ORDER BY o.order_date DESC,
        o.order_id DESC
    """)

    return render_template_string(
        PAGE,
        page="orders",
        rows=rows
    )


# PLACE ORDER BACKEND

@app.route("/place_order", methods=["GET", "POST"])
def place_order():

    customers = query("""
        SELECT customer_id, customer_name
        FROM customers
        ORDER BY customer_name
    """)

    menu_items = query("""
        SELECT item_id, item_name, price
        FROM menu_items
        ORDER BY item_id
    """)

    error = ""

    if request.method == "POST":

        if request.form.get("token") != form_token:
            return "Invalid request", 400

        try:

            customer_id = int(
                request.form["customer_id"]
            )

            method = request.form["method"]

            selected_items = []

            total = Decimal("0.00")

            if customer_id not in [
                c["customer_id"] for c in customers
            ]:
                raise ValueError("Invalid customer.")

            if method not in ["Cash", "UPI", "Card"]:
                raise ValueError("Invalid payment method.")

            for item in menu_items:

                quantity = int(
                    request.form.get(
                        "qty_" + str(item["item_id"]),
                        "0"
                    )
                )

                if quantity < 0 or quantity > 100:

                    raise ValueError(
                        "Quantity must be between 0 and 100."
                    )

                if quantity > 0:

                    selected_items.append(
                        (
                            item["item_id"],
                            quantity,
                            item["price"]
                        )
                    )

                    total += quantity * item["price"]

            if not selected_items:

                raise ValueError(
                    "Please select at least one food item."
                )

            if total > Decimal("99999999.99"):

                raise ValueError(
                    "Order amount is too large."
                )

            connection = get_connection()
            cursor = connection.cursor()

            try:

                # INSERT INTO ORDERS

                cursor.execute("""
                    INSERT INTO orders
                    (customer_id, status)
                    VALUES (%s, 'Completed')
                """, (customer_id,))

                order_id = cursor.lastrowid

                # INSERT INTO ORDER ITEMS

                for item in selected_items:

                    cursor.execute("""
                        INSERT INTO order_items
                        (order_id, item_id,
                         quantity, unit_price)

                        VALUES (%s, %s, %s, %s)

                    """, (
                        order_id,
                        item[0],
                        item[1],
                        item[2]
                    ))

                # INSERT INTO PAYMENTS

                cursor.execute("""
                    INSERT INTO payments
                    (order_id, amount, method, status)

                    VALUES (%s, %s, %s, 'Paid')

                """, (order_id, total, method))

                # SAVE TRANSACTION

                connection.commit()

            except Exception:

                connection.rollback()
                raise

            finally:

                cursor.close()
                connection.close()

            return redirect("/")

        except ValueError as e:

            error = str(e)

        except mysql.connector.Error as e:

            print(e)
            error = "Unable to save order."

    return render_template_string(
        PAGE,
        page="place_order",
        customers=customers,
        menu_items=menu_items,
        error=error,
        token=form_token
    )


# CUSTOMER MANAGEMENT BACKEND

@app.route("/customers", methods=["GET", "POST"])
def customers():
    error = ""

    if request.method == "POST":

        if request.form.get("token") != form_token:
            return "Invalid request", 400

        name = request.form.get("customer_name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()

        if not name or len(name) > 100:
            error = "Please enter a valid customer name."

        elif len(phone) > 15 or len(email) > 100:
            error = "Invalid phone number or email."

        else:
            try:
                execute("""
                    INSERT INTO customers
                    (customer_name, phone, email)
                    VALUES (%s, %s, %s)
                """, (name, phone or None, email or None))

                return redirect("/customers")

            except mysql.connector.Error as e:
                print(e)

                if e.errno == 1062:
                    error = "Phone number already exists."
                else:
                    error = "Unable to add customer."

    rows = query("""
        SELECT * FROM customers
        ORDER BY customer_id
    """)

    return render_template_string(
        PAGE,
        page="customers",
        rows=rows,
        error=error,
        token=form_token
    )
# START THE WEBSITE

if __name__ == "__main__":

    password = os.getenv("DB_PASSWORD")
    if password is None:
        password = getpass("Enter restaurant app password: ")

    try:
        connection = get_connection()
        connection.close()

        print("Database connected successfully!")

    except mysql.connector.Error as error:
        print("Database connection failed:", error)
        raise SystemExit(1)

    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT","5000")),
        debug=False
    )
