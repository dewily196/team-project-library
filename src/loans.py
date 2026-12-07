from flask import Flask, jsonify, request
import sqlite3, requests

app = Flask(__name__)
DB_NAME = "library.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT, book_id INTEGER, reader_id INTEGER, status TEXT)""")

@app.route("/loans", methods=["POST"])
def issue_book():
    data = request.json
    r_resp = requests.get(f"http://localhost:5002/readers/{data['reader_id']}")
    if r_resp.status_code != 200:
        return jsonify({"error": "Читатель не найден"}), 404
    b_resp = requests.put(f"http://localhost:5001/books/{data['book_id']}/stock", json={"delta": -1})
    if b_resp.status_code != 200:
        return jsonify({"error": "Книги нет в наличии"}), 400
    with sqlite3.connect(DB_NAME) as conn:
        cur = conn.execute("INSERT INTO loans (book_id, reader_id, status) VALUES (?, ?, 'issued')",
                           (data["book_id"], data["reader_id"]))
        loan_id = cur.lastrowid
    return jsonify({"loan_id": loan_id, "status": "issued"}), 201

@app.route("/loans/<int:loan_id>/return", methods=["PUT"])
def return_book(loan_id):
    with sqlite3.connect(DB_NAME) as conn:
        row = conn.execute("SELECT book_id FROM loans WHERE id=? AND status='issued'", (loan_id,)).fetchone()
        if not row:
            return jsonify({"error": "Выдача не найдена"}), 404
        requests.put(f"http://localhost:5001/books/{row[0]}/stock", json={"delta": 1})
        conn.execute("UPDATE loans SET status='returned' WHERE id=?", (loan_id,))
    return jsonify({"loan_id": loan_id, "status": "returned"}), 200

if __name__ == "__main__":
    init_db()
    app.run(port=5003)
