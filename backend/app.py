import os
from flask import Flask, jsonify, request
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)
CORS(app)

def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME", "ecommerce"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
        port=os.getenv("DB_PORT", "5432")
    )

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200

@app.route("/api/products", methods=["GET"])
def get_products():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT id, name, description, price, stock FROM products ORDER BY id;")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    for r in rows:
        r["price"] = float(r["price"])
    return jsonify(rows), 200

@app.route("/api/orders", methods=["POST"])
def create_order():
    data = request.get_json() or {}
    product_id = data.get("product_id")
    quantity = int(data.get("quantity", 1))

    if not product_id or quantity < 1:
        return jsonify({"error": "Valid product_id and quantity are required"}), 400

    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT price, stock FROM products WHERE id = %s;", (product_id,))
    product = cur.fetchone()

    if not product:
        cur.close()
        conn.close()
        return jsonify({"error": "Product not found"}), 404

    if product["stock"] < quantity:
        cur.close()
        conn.close()
        return jsonify({"error": "Insufficient stock"}), 400

    total = float(product["price"]) * quantity
    cur.execute(
        "INSERT INTO orders (product_id, quantity, total_price, status) VALUES (%s, %s, %s, 'PAID_SIMULATED') RETURNING id, status, total_price;",
        (product_id, quantity, total)
    )
    order = cur.fetchone()
    cur.execute("UPDATE products SET stock = stock - %s WHERE id = %s;", (quantity, product_id))
    conn.commit()
    cur.close()
    conn.close()

    return jsonify({
        "order_id": order["id"],
        "status": order["status"],
        "total_price": float(order["total_price"])
    }), 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)

