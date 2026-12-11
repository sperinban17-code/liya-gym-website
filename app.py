
import sqlite3
from flask import Flask, request, jsonify, render_template, session, redirect, url_for
import os
from flask_cors import CORS

app = Flask(__name__)
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "local-development-key-change-before-deployment"
)

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")
CORS(app, resources={
    r"/api/*": {"origins": "http://127.0.0.1:5500"}
})

# Create database and table
def init_db():
    conn = sqlite3.connect("liya_gym.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS enquiries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            goal TEXT NOT NULL,
            membership TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def home():
    return jsonify({
        "message": "Liya Gym Backend is Running!"
    })
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            return redirect(url_for("admin"))

        return render_template(
            "login.html",
            error="Invalid username or password"
        )

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("admin_logged_in", None)
    return redirect(url_for("login"))
@app.route("/admin")
def admin():
    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))

    return render_template("admin.html")
@app.route("/api/enquiry", methods=["POST"])
def enquiry():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid data"}), 400

    name = data.get("name", "").strip()
    phone = data.get("phone", "").strip()
    goal = data.get("goal", "").strip()
    membership = data.get("membership", "").strip()

    if not all([name, phone, goal, membership]):
        return jsonify({"error": "All fields are required"}), 400

    if not phone.isdigit() or len(phone) != 10:
        return jsonify({"error": "Enter a valid 10-digit phone number"}), 400

    conn = sqlite3.connect("liya_gym.db")
    conn.execute(
        """INSERT INTO enquiries (name, phone, goal, membership)
           VALUES (?, ?, ?, ?)""",
        (name, phone, goal, membership)
    )
    conn.commit()
    conn.close()

    return jsonify({
        "message": "Enquiry saved successfully!"
    }), 201
@app.route("/api/enquiries", methods=["GET"])
def get_enquiries():
    if not session.get("admin_logged_in"):
        return jsonify({"error": "Unauthorized access"}), 401

    conn = sqlite3.connect("liya_gym.db")
    conn.row_factory = sqlite3.Row

    rows = conn.execute(
        "SELECT id, name, phone, goal, membership FROM enquiries ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return jsonify([dict(row) for row in rows])
@app.route("/api/enquiries/<int:enquiry_id>", methods=["DELETE"])
def delete_enquiry(enquiry_id):
    if not session.get("admin_logged_in"):
        return jsonify({"error": "Unauthorized access"}), 401

    conn = sqlite3.connect("liya_gym.db")

    cursor = conn.execute(
        "DELETE FROM enquiries WHERE id = ?",
        (enquiry_id,)
    )

    conn.commit()
    deleted = cursor.rowcount
    conn.close()

    if deleted == 0:
        return jsonify({"error": "Enquiry not found"}), 404

    return jsonify({"message": "Enquiry deleted successfully!"})
if __name__ == "__main__":
    init_db()
    app.run(debug=False)


