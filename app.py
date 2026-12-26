
import os
from functools import wraps

from flask import (
    Flask, render_template, jsonify, request,
    session, redirect, url_for
)

from database import get_connection


# ================= FLASK APP =================

app = Flask(__name__)

# ================= ADMIN LOGIN SETTINGS =================

app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "dev-only-change-this-secret-before-use"
)

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")

print("APP LOCATION:", os.path.abspath(__file__))
print("TEMPLATE FOLDER:", os.path.abspath(app.template_folder))


# =========================================================
# ADMIN PROTECTION
# =========================================================

def admin_required(api=False):
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):

            if not session.get("is_admin"):
                if api:
                    return jsonify({
                        "error": "Admin login required"
                    }), 401

                return redirect(url_for("admin_login"))

            return function(*args, **kwargs)

        return wrapper
    return decorator


# =========================================================
# ADMIN LOGIN
# =========================================================

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if not ADMIN_PASSWORD:
        return (
            "Admin password is not configured. "
            "Set ADMIN_PASSWORD in your terminal.",
            500
        )

    if request.method == "POST":

        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session.clear()
            session["is_admin"] = True

            return redirect(url_for("admin_orders"))

        return render_template(
            "admin_login.html",
            error="Invalid username or password"
        ), 401

    return render_template("admin_login.html")


# =========================================================
# ADMIN LOGOUT
# =========================================================

@app.route("/admin/logout", methods=["POST"])
@admin_required()
def admin_logout():

    session.clear()

    return redirect(url_for("admin_login"))


# =========================================================
# PAGE ROUTES
# =========================================================

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/shop")
def shop():
    return render_template("shop.html")


@app.route("/cart")
def cart():
    return render_template("cart.html")


@app.route("/blog")
def blog():
    return render_template("blog.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


@app.route("/checkout")
def checkout():
    return render_template("checkout.html")


@app.route("/admin/orders")
@admin_required()
def admin_orders():
    return render_template("admin_orders.html")


@app.route("/admin/products")
@admin_required()
def admin_products():
    return render_template("admin_products.html")


# =========================================================
# GET ALL PRODUCTS - PUBLIC
# =========================================================

@app.route("/api/products", methods=["GET"])
def get_products():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT *
            FROM products
            ORDER BY id DESC
        """)

        products = cursor.fetchall()
        return jsonify(products)

    except Exception:
        app.logger.exception("Failed to get products")
        return jsonify({"error": "Failed to get products"}), 500

    finally:
        cursor.close()
        connection.close()


# =========================================================
# GET ONE PRODUCT - PUBLIC
# =========================================================

@app.route("/api/products/<int:product_id>", methods=["GET"])
def get_product(product_id):

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT *
            FROM products
            WHERE id = %s
        """, (product_id,))

        product = cursor.fetchone()

        if product:
            return jsonify(product)

        return jsonify({"error": "Product not found"}), 404

    except Exception:
        app.logger.exception("Failed to get product")
        return jsonify({"error": "Failed to get product"}), 500

    finally:
        cursor.close()
        connection.close()


# =========================================================
# ADD PRODUCT - ADMIN ONLY
# =========================================================

@app.route("/api/products", methods=["POST"])
@admin_required(api=True)
def add_product():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "No product data received"}), 400

    name = data.get("name")
    brand = data.get("brand")
    price = data.get("price")
    image = data.get("image")
    category = data.get("category")
    stock = data.get("stock")
    description = data.get("description")

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Product name is required"}), 400

    if price is None:
        return jsonify({"error": "Product price is required"}), 400

    if stock is None:
        return jsonify({"error": "Product stock is required"}), 400

    try:
        price = float(price)
        stock = int(stock)

        if price < 0 or stock < 0:
            return jsonify({
                "error": "Price and stock cannot be negative"
            }), 400

    except (ValueError, TypeError):
        return jsonify({
            "error": "Price must be numeric and stock must be a whole number"
        }), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO products
            (name, brand, price, image, category, stock, description)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            name.strip(), brand, price, image,
            category, stock, description
        ))

        connection.commit()

        return jsonify({
            "message": "Product added successfully!",
            "product_id": cursor.lastrowid
        }), 201

    except Exception:
        connection.rollback()
        app.logger.exception("Failed to add product")
        return jsonify({"error": "Failed to add product"}), 500

    finally:
        cursor.close()
        connection.close()


# =========================================================
# UPDATE PRODUCT - ADMIN ONLY
# =========================================================

@app.route("/api/products/<int:product_id>", methods=["PUT"])
@admin_required(api=True)
def update_product(product_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "No product data received"}), 400

    name = data.get("name")
    brand = data.get("brand")
    price = data.get("price")
    image = data.get("image")
    category = data.get("category")
    stock = data.get("stock")
    description = data.get("description")

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Product name is required"}), 400

    try:
        price = float(price)
        stock = int(stock)

        if price < 0 or stock < 0:
            return jsonify({
                "error": "Price and stock cannot be negative"
            }), 400

    except (ValueError, TypeError):
        return jsonify({"error": "Invalid price or stock"}), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE products
            SET name = %s,
                brand = %s,
                price = %s,
                image = %s,
                category = %s,
                stock = %s,
                description = %s
            WHERE id = %s
        """, (
            name.strip(), brand, price, image,
            category, stock, description, product_id
        ))

        if cursor.rowcount == 0:
            connection.rollback()
            return jsonify({
                "error": "Product not found or no changes made"
            }), 404

        connection.commit()

        return jsonify({
            "message": "Product updated successfully!"
        })

    except Exception:
        connection.rollback()
        app.logger.exception("Failed to update product")
        return jsonify({"error": "Failed to update product"}), 500

    finally:
        cursor.close()
        connection.close()


# =========================================================
# DELETE PRODUCT - ADMIN ONLY
# =========================================================

@app.route("/api/products/<int:product_id>", methods=["DELETE"])
@admin_required(api=True)
def delete_product(product_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            DELETE FROM products
            WHERE id = %s
        """, (product_id,))

        if cursor.rowcount == 0:
            connection.rollback()
            return jsonify({"error": "Product not found"}), 404

        connection.commit()

        return jsonify({
            "message": "Product deleted successfully!"
        })

    except Exception:
        connection.rollback()
        app.logger.exception("Failed to delete product")
        return jsonify({"error": "Failed to delete product"}), 500

    finally:
        cursor.close()
        connection.close()


# =========================================================
# CONTACT FORM - PUBLIC
# =========================================================

@app.route("/api/contact", methods=["POST"])
def contact_message():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "No data received"}), 400

    name = data.get("name")
    email = data.get("email")
    subject = data.get("subject")
    message = data.get("message")

    if not name or not email or not message:
        return jsonify({
            "error": "Name, email, and message are required"
        }), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO contact_messages
            (name, email, subject, message)
            VALUES (%s, %s, %s, %s)
        """, (name, email, subject, message))

        connection.commit()

        return jsonify({
            "message": "Your message has been sent successfully!"
        }), 201

    except Exception:
        connection.rollback()
        app.logger.exception("Failed to save contact message")
        return jsonify({"error": "Failed to save contact message"}), 500

    finally:
        cursor.close()
        connection.close()


# =========================================================
# NEWSLETTER - PUBLIC
# =========================================================

@app.route("/api/newsletter", methods=["POST"])
def newsletter():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "No data received"}), 400

    email = data.get("email")

    if not isinstance(email, str) or not email.strip():
        return jsonify({"error": "Email is required"}), 400

    email = email.strip().lower()

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO newsletter (email)
            VALUES (%s)
        """, (email,))

        connection.commit()

        return jsonify({
            "message": "You have successfully subscribed!"
        }), 201

    except Exception:
        connection.rollback()
        app.logger.exception("Failed to subscribe to newsletter")
        return jsonify({"error": "Failed to subscribe"}), 500

    finally:
        cursor.close()
        connection.close()


# =========================================================
# PLACE ORDER - PUBLIC
# =========================================================

@app.route("/api/place-order", methods=["POST"])
def place_order():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "No order data received"}), 400

    name = data.get("name")
    email = data.get("email")
    phone = data.get("phone")
    address = data.get("address")
    cart = data.get("cart")

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Name is required"}), 400

    if not isinstance(email, str) or not email.strip():
        return jsonify({"error": "Email is required"}), 400

    if not isinstance(phone, str) or not phone.strip():
        return jsonify({"error": "Phone is required"}), 400

    if not isinstance(address, str) or not address.strip():
        return jsonify({"error": "Address is required"}), 400

    if not isinstance(cart, list) or not cart:
        return jsonify({"error": "Cart is empty"}), 400

    name = name.strip()
    email = email.strip().lower()
    phone = phone.strip()
    address = address.strip()

    validated_items = []

    try:
        for item in cart:
            if not isinstance(item, dict):
                return jsonify({"error": "Invalid cart item"}), 400

            product_id = int(item["product_id"])
            quantity = int(item["quantity"])

            if product_id <= 0 or quantity <= 0:
                return jsonify({
                    "error": "Invalid product ID or quantity"
                }), 400

            validated_items.append({
                "product_id": product_id,
                "quantity": quantity
            })

    except (KeyError, ValueError, TypeError):
        return jsonify({
            "error": "Each cart item needs a valid product_id and quantity"
        }), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        # FIND OR CREATE CUSTOMER

        cursor.execute("""
            SELECT id
            FROM customers
            WHERE LOWER(email) = %s
            LIMIT 1
        """, (email,))

        existing_customer = cursor.fetchone()

        if existing_customer:
            customer_id = existing_customer[0]

            cursor.execute("""
                UPDATE customers
                SET name = %s,
                    phone = %s,
                    address = %s
                WHERE id = %s
            """, (name, phone, address, customer_id))

        else:
            cursor.execute("""
                INSERT INTO customers
                (name, email, phone, address)
                VALUES (%s, %s, %s, %s)
            """, (name, email, phone, address))

            customer_id = cursor.lastrowid

        # CHECK PRODUCT PRICES AND STOCK

        total_amount = 0
        order_items_data = []

        for item in validated_items:
            cursor.execute("""
                SELECT price, stock
                FROM products
                WHERE id = %s
                FOR UPDATE
            """, (item["product_id"],))

            product = cursor.fetchone()

            if not product:
                raise ValueError(
                    f"Product {item['product_id']} was not found"
                )

            price = float(product[0])
            stock = int(product[1])
            quantity = item["quantity"]

            if stock < quantity:
                raise ValueError(
                    f"Not enough stock for product {item['product_id']}"
                )

            total_amount += price * quantity

            order_items_data.append({
                "product_id": item["product_id"],
                "quantity": quantity,
                "price": price
            })

        # CREATE ORDER

        cursor.execute("""
            INSERT INTO orders
            (customer_id, total_amount, status)
            VALUES (%s, %s, %s)
        """, (customer_id, total_amount, "Pending"))

        order_id = cursor.lastrowid

        # SAVE ITEMS AND REDUCE STOCK

        for item in order_items_data:
            cursor.execute("""
                INSERT INTO order_items
                (order_id, product_id, quantity, price)
                VALUES (%s, %s, %s, %s)
            """, (
                order_id,
                item["product_id"],
                item["quantity"],
                item["price"]
            ))

            cursor.execute("""
                UPDATE products
                SET stock = stock - %s
                WHERE id = %s
            """, (
                item["quantity"],
                item["product_id"]
            ))

        connection.commit()

        return jsonify({
            "message": "Order placed successfully!",
            "order_id": order_id,
            "total_amount": round(total_amount, 2)
        }), 201

    except ValueError as error:
        connection.rollback()
        return jsonify({"error": str(error)}), 400

    except Exception:
        connection.rollback()
        app.logger.exception("Failed to place order")
        return jsonify({"error": "Failed to place order"}), 500

    finally:
        cursor.close()
        connection.close()


# =========================================================
# GET ALL ORDERS - ADMIN ONLY
# =========================================================

@app.route("/api/orders", methods=["GET"])
@admin_required(api=True)
def get_orders():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                orders.id,
                customers.name,
                customers.email,
                customers.phone,
                customers.address,
                orders.total_amount,
                orders.status,
                orders.created_at
            FROM orders
            JOIN customers
                ON orders.customer_id = customers.id
            ORDER BY orders.id DESC
        """)

        orders = cursor.fetchall()
        return jsonify(orders)

    except Exception:
        app.logger.exception("Failed to get orders")
        return jsonify({"error": "Failed to get orders"}), 500

    finally:
        cursor.close()
        connection.close()


# =========================================================
# UPDATE ORDER STATUS - ADMIN ONLY
# =========================================================

@app.route(
    "/api/orders/<int:order_id>/status",
    methods=["PUT"]
)
@admin_required(api=True)
def update_order_status(order_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "No status data received"}), 400

    new_status = data.get("status")

    allowed_statuses = [
        "Pending",
        "Confirmed",
        "Shipped",
        "Delivered",
        "Cancelled"
    ]

    if new_status not in allowed_statuses:
        return jsonify({"error": "Invalid order status"}), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT id
            FROM orders
            WHERE id = %s
        """, (order_id,))

        if cursor.fetchone() is None:
            return jsonify({"error": "Order not found"}), 404

        cursor.execute("""
            UPDATE orders
            SET status = %s
            WHERE id = %s
        """, (new_status, order_id))

        connection.commit()

        return jsonify({
            "message": "Order status updated successfully!"
        })

    except Exception:
        connection.rollback()
        app.logger.exception("Failed to update order status")
        return jsonify({"error": "Failed to update order status"}), 500

    finally:
        cursor.close()
        connection.close()


# =========================================================
# GET ORDER DETAILS - ADMIN ONLY
# =========================================================

@app.route("/api/orders/<int:order_id>", methods=["GET"])
@admin_required(api=True)
def get_order_details(order_id):

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                orders.id AS order_id,
                customers.name,
                customers.email,
                customers.phone,
                customers.address,
                orders.total_amount,
                orders.status,
                orders.created_at,
                products.name AS product_name,
                products.image,
                order_items.product_id,
                order_items.quantity,
                order_items.price
            FROM orders
            JOIN customers
                ON orders.customer_id = customers.id
            JOIN order_items
                ON orders.id = order_items.order_id
            JOIN products
                ON order_items.product_id = products.id
            WHERE orders.id = %s
        """, (order_id,))

        order_details = cursor.fetchall()

        if not order_details:
            return jsonify({"error": "Order not found"}), 404

        return jsonify(order_details)

    except Exception:
        app.logger.exception("Failed to get order details")
        return jsonify({"error": "Failed to get order details"}), 500

    finally:
        cursor.close()
        connection.close()

    
# =========================================================
# RUN FLASK
# =========================================================

if __name__ == "__main__":
    app.run(debug=True)
