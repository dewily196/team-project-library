from flask import Flask, jsonify, request
import sqlite3

app = Flask(__name__)
DB_NAME = "library.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT, author TEXT, available INTEGER)""")

@app.route("/books", methods=["GET"])
def get_books():
    with sqlite3.connect(DB_NAME) as conn:
        rows = conn.execute("SELECT id, title, author, available FROM books").fetchall()
    return jsonify([{"id": r[0], "title": r[1], "author": r[2], "available": r[3]} for r in rows])

@app.route("/books", methods=["POST"])
def add_book():
    data = request.json
    with sqlite3.connect(DB_NAME) as conn:
        cur = conn.execute("INSERT INTO books (title, author, available) VALUES (?, ?, ?)",
                           (data["title"], data["author"], data.get("count", 1)))
        book_id = cur.lastrowid
    return jsonify({"id": book_id, "title": data["title"], "available": data.get("count", 1)}), 201

@app.route("/books/<int:book_id>/stock", methods=["PUT"])
def update_stock(book_id):
    delta = request.json.get("delta", 0)
    with sqlite3.connect(DB_NAME) as conn:
        row = conn.execute("SELECT available FROM books WHERE id=?", (book_id,)).fetchone()
        if not row or row[0] + delta < 0:
            return jsonify({"error": "Недоступно"}), 400
        new_val = row[0] + delta
        conn.execute("UPDATE books SET available=? WHERE id=?", (new_val, book_id))
    return jsonify({"id": book_id, "available": new_val}), 200

if __name__ == "__main__":
    init_db()
    app.run(port=5001)
