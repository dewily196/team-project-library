import requests

def test_library_workflow():
    b = requests.post("http://localhost:5001/books", json={"title": "Война и мир", "author": "Толстой", "count": 2})
    assert b.status_code == 201
    book_id = b.json()["id"]

    r = requests.post("http://localhost:5002/readers", json={"name": "Шатеев Иван"})
    assert r.status_code == 201
    reader_id = r.json()["id"]

    l = requests.post("http://localhost:5003/loans", json={"book_id": book_id, "reader_id": reader_id})
    assert l.status_code == 201
    loan_id = l.json()["loan_id"]

    rep = requests.get("http://localhost:5004/reports/summary").json()
    assert rep["available_books_total"] == 1
    assert rep["active_loans_count"] == 1

    ret = requests.put(f"http://localhost:5003/loans/{loan_id}/return")
    assert ret.status_code == 200
