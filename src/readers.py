from flask import Flask, jsonify, request
import sqlite3

app = Flask(__name__)
DB_NAME = "library.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS readers (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT)")

@app.route("/readers", methods=["POST"])
def add_reader():
    name = request.json["name"]
    with sqlite3.connect(DB_NAME) as conn:
        cur = conn.execute("INSERT INTO readers (name) VALUES (?)", (name,))
        reader_id = cur.lastrowid
    return jsonify({"id": reader_id, "name": name}), 201

@app.route("/readers/<int:reader_id>", methods=["GET"])
def get_reader(reader_id):
    with sqlite3.connect(DB_NAME) as conn:
        row = conn.execute("SELECT id, name FROM readers WHERE id=?", (reader_id,)).fetchone()
    if not row:
        return jsonify({"error": "Читатель не найден"}), 404
    return jsonify({"id": row[0], "name": row[1]}), 200

if __name__ == "__main__":
    init_db()
    app.run(port=5002)
