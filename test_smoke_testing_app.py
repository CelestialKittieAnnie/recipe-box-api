import sqlite3

from app import create_app
from app.extensions import db

app = create_app("testing")
with app.app_context():
    db.create_all()

with app.test_client() as client:
    reg_res = client.post(
        "/register",
        json={
            "username": "test_user",
            "email": "test_user@example.com",
            "password": "password123",
        },
    )
    print("register:", reg_res.status_code, reg_res.get_json())

    login_res = client.post(
        "/login",
        json={
            "username": "test_user",
            "password": "password123",
        },
    )
    print("login:", login_res.status_code, login_res.get_json())

dev_conn = sqlite3.connect("recipes.db")
test_conn = sqlite3.connect("test_recipes.db")
print("dev users:", dev_conn.execute("SELECT COUNT(*) FROM users").fetchone()[0])
print("test users:", test_conn.execute("SELECT COUNT(*) FROM users").fetchone()[0])
dev_conn.close()
test_conn.close()
