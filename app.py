from flask import Flask, render_template, request, redirect, session, url_for
from functools import wraps
import os
import sqlite3

app = Flask(__name__)

DATABASE = "tasty_town.db"

app.secret_key = os.environ.get("SECRET_KEY")

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")


# DATABASE CONNECTION
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# CREATE DATABASE TABLES
def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            password TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS food_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            image TEXT,
            category TEXT,
            available INTEGER DEFAULT 1
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            total_amount REAL NOT NULL,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            food_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (food_id) REFERENCES food_items(id)
        )
    """)

    conn.commit()
    conn.close()


# ADMIN LOGIN REQUIRED
def admin_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin"))

        return function(*args, **kwargs)

    return wrapper


# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# ADMIN LOGIN PAGE
@app.route("/admin")
def admin():
    return render_template("admin.html")


# ADMIN LOGIN - GET AND POST FIXED
@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():

    if request.method == "GET":
        return render_template("admin.html")

    username = request.form.get("username", "")
    password = request.form.get("password", "")

    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        session["admin_logged_in"] = True
        return redirect(url_for("admin_dashboard"))

    return "Invalid username or password. Please try again."


# ADMIN DASHBOARD
@app.route("/admin-dashboard")
@admin_required
def admin_dashboard():

    conn = get_db_connection()

    food_count = conn.execute(
        "SELECT COUNT(*) FROM food_items"
    ).fetchone()[0]

    order_count = conn.execute(
        "SELECT COUNT(*) FROM orders"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "admin_dashboard.html",
        food_count=food_count,
        order_count=order_count
    )


# MANAGE FOODS PAGE
@app.route("/admin-foods")
@admin_required
def admin_foods():

    conn = get_db_connection()

    foods = conn.execute(
        "SELECT * FROM food_items ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template(
        "admin_foods.html",
        foods=foods
    )


# ADD FOOD
@app.route("/add-food", methods=["POST"])
@admin_required
def add_food():

    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    price = request.form.get("price", "").strip()
    category = request.form.get("category", "").strip()

    if not name or not price:
        return "Food name and price are required.", 400

    try:
        price = float(price)

        if price <= 0:
            return "Price must be greater than zero.", 400

    except ValueError:
        return "Please enter a valid price.", 400

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO food_items
        (name, description, price, category)
        VALUES (?, ?, ?, ?)
    """, (name, description, price, category))

    conn.commit()
    conn.close()

    return redirect(url_for("admin_foods"))


# DELETE FOOD
@app.route("/delete-food/<int:food_id>", methods=["POST"])
@admin_required
def delete_food(food_id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM food_items WHERE id = ?",
        (food_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("admin_foods"))


# EDIT FOOD
@app.route("/edit-food/<int:food_id>", methods=["GET", "POST"])
@admin_required
def edit_food(food_id):

    conn = get_db_connection()

    food = conn.execute(
        "SELECT * FROM food_items WHERE id = ?",
        (food_id,)
    ).fetchone()

    if food is None:
        conn.close()
        return "Food not found", 404

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        price = request.form.get("price", "").strip()
        category = request.form.get("category", "").strip()

        if not name or not price:
            conn.close()
            return "Name and price are required.", 400

        try:
            price = float(price)

            if price <= 0:
                raise ValueError

        except ValueError:
            conn.close()
            return "Invalid price.", 400

        conn.execute("""
            UPDATE food_items
            SET name = ?,
                description = ?,
                price = ?,
                category = ?
            WHERE id = ?
        """, (name, description, price, category, food_id))

        conn.commit()
        conn.close()

        return redirect(url_for("admin_foods"))

    conn.close()

    return render_template(
        "edit_food.html",
        food=food
    )


# ADMIN LOGOUT
@app.route("/admin-logout")
def admin_logout():

    session.clear()

    return redirect(url_for("admin"))


# RUN APPLICATION
if __name__ == "__main__":

    init_db()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )