from flask import Flask, jsonify
import sqlite3

app = Flask(__name__)
DB_NAME = "library.db"

@app.route("/reports/summary", methods=["GET"])
def summary():
    with sqlite3.connect(DB_NAME) as conn:
        total_books = conn.execute("SELECT COALESCE(SUM(available), 0) FROM books").fetchone()[0]
        active_loans = conn.execute("SELECT COUNT(*) FROM loans WHERE status='issued'").fetchone()[0]
    return jsonify({"available_books_total": total_books, "active_loans_count": active_loans}), 200

if __name__ == "__main__":
    app.run(port=5004)
