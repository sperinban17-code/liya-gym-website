
import sqlite3
import os
import requests
from pathlib import Path

from flask import (
    Flask,
    request,
    jsonify,
    render_template,
    session,
    redirect,
    url_for,
    send_from_directory
)

from flask_cors import CORS


# --------------------------------
# 1. APPLICATION CONFIGURATION
# --------------------------------

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "liya_gym.db"

app.secret_key = os.getenv(
    "SECRET_KEY",
    "local-development-secret-change-in-production"
)

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

ZAPIER_WEBHOOK_URL = os.getenv("ZAPIER_WEBHOOK_URL")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("RENDER") is not None
)


# --------------------------------
# 2. CORS CONFIGURATION
# --------------------------------

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": os.getenv(
                "FRONTEND_ORIGIN",
                "http://127.0.0.1:5500"
            )
        }
    }
)


# --------------------------------
# 3. DATABASE INITIALIZATION
# --------------------------------

def init_db():

    with sqlite3.connect(DATABASE) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS enquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                goal TEXT NOT NULL,
                membership TEXT NOT NULL
            )
        """)


init_db()


# --------------------------------
# 4. DATABASE CONNECTION
# --------------------------------

def get_db_connection():

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    return conn


# --------------------------------
# 5. ADMIN LOGIN CHECK
# --------------------------------

def admin_is_logged_in():

    return session.get("admin_logged_in") is True


# --------------------------------
# 6. HOME ROUTE
# --------------------------------

@app.route("/")
def home():

    return send_from_directory(
        BASE_DIR,
        "index.html"
    )


# --------------------------------
# 7. STATIC FILES
# --------------------------------

@app.route("/static/<path:filename>")
def serve_static(filename):

    return send_from_directory(
        BASE_DIR / "static",
        filename
    )


# --------------------------------
# 8. ASSETS FILES
# --------------------------------

@app.route("/assets/<path:filename>")
def serve_assets(filename):

    return send_from_directory(
        BASE_DIR / "assets",
        filename
    )


# --------------------------------
# 9. ADMIN LOGIN
# --------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get(
            "username", ""
        ).strip()

        password = request.form.get(
            "password", ""
        )

        if (
            ADMIN_USERNAME
            and ADMIN_PASSWORD
            and username == ADMIN_USERNAME
            and password == ADMIN_PASSWORD
        ):

            session.clear()
            session["admin_logged_in"] = True

            return redirect(url_for("admin"))

        return render_template(
            "login.html",
            error="Invalid username or password"
        )

    return render_template("login.html")


# --------------------------------
# 10. ADMIN LOGOUT
# --------------------------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


# --------------------------------
# 11. ADMIN DASHBOARD
# --------------------------------

@app.route("/admin")
def admin():

    if not admin_is_logged_in():

        return redirect(url_for("login"))

    return render_template("admin.html")


# --------------------------------
# 12. CUSTOMER ENQUIRY SUBMISSION
# --------------------------------

@app.route("/api/enquiry", methods=["POST"])
def enquiry():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid data"
        }), 400

    values = {}

    field_limits = {
        "name": 100,
        "phone": 10,
        "goal": 100,
        "membership": 100
    }

    for field, max_length in field_limits.items():

        value = data.get(field)

        if not isinstance(value, str):

            return jsonify({
                "error": f"Invalid {field}"
            }), 400

        value = value.strip()

        if not value or len(value) > max_length:

            return jsonify({
                "error": f"Invalid {field}"
            }), 400

        values[field] = value

    phone = values["phone"]

    if not phone.isdigit() or len(phone) != 10:

        return jsonify({
            "error": "Enter a valid 10-digit phone number"
        }), 400

    conn = get_db_connection()

    try:

        conn.execute(
            """
            INSERT INTO enquiries
            (name, phone, goal, membership)
            VALUES (?, ?, ?, ?)
            """,
            (
                values["name"],
                phone,
                values["goal"],
                values["membership"]
            )
        )

        conn.commit()

    finally:
        conn.close()

    # Send enquiry details to Zapier

    if ZAPIER_WEBHOOK_URL:

        try:

            response = requests.post(
                ZAPIER_WEBHOOK_URL,
                json=values,
                timeout=5
            )

            response.raise_for_status()

        except requests.RequestException as error:

            app.logger.error(
                "Zapier webhook failed: %s",
                error
            )

    return jsonify({
        "message": "Enquiry saved successfully!"
    }), 201


# --------------------------------
# 13. VIEW ENQUIRIES - ADMIN ONLY
# --------------------------------

@app.route("/api/enquiries", methods=["GET"])
def get_enquiries():

    if not admin_is_logged_in():

        return jsonify({
            "error": "Unauthorized access"
        }), 401

    conn = get_db_connection()

    try:

        rows = conn.execute(
            """
            SELECT id, name, phone, goal, membership
            FROM enquiries
            ORDER BY id DESC
            """
        ).fetchall()

    finally:
        conn.close()

    return jsonify([
        dict(row) for row in rows
    ])


# --------------------------------
# 14. DELETE ENQUIRY - ADMIN ONLY
# --------------------------------

@app.route(
    "/api/enquiries/<int:enquiry_id>",
    methods=["DELETE"]
)
def delete_enquiry(enquiry_id):

    if not admin_is_logged_in():

        return jsonify({
            "error": "Unauthorized access"
        }), 401

    conn = get_db_connection()

    try:

        cursor = conn.execute(
            """
            DELETE FROM enquiries
            WHERE id = ?
            """,
            (enquiry_id,)
        )

        deleted = cursor.rowcount
        conn.commit()

    finally:
        conn.close()

    if deleted == 0:

        return jsonify({
            "error": "Enquiry not found"
        }), 404

    return jsonify({
        "message": "Enquiry deleted successfully!"
    })


# --------------------------------
# 15. START APPLICATION
# --------------------------------

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5001)),
        debug=False
    )
