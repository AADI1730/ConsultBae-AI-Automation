from flask import Flask, jsonify, request
import sqlite3
from pathlib import Path

app = Flask(__name__)

# ================= PROJECT PATH =================

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "consultbae.db"


# ================= DATABASE CONNECTION =================

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ================= GET PEOPLE =================

@app.route("/people", methods=["GET"])
def get_people():

    conn = get_connection()

    rows = conn.execute("""
        SELECT
            id,
            name,
            email,
            phone,
            city,
            skills
        FROM people
        WHERE skills IS NOT NULL
        AND TRIM(skills) != ''
    """).fetchall()

    conn.close()

    return jsonify([
        dict(row)
        for row in rows
    ])


# ================= UPDATE CATEGORY =================

@app.route("/update-category", methods=["POST"])
def update_category():

    data = request.get_json(silent=True) or {}

    person_id = data.get("id")
    category = data.get("category")

    if not person_id or not category:

        return jsonify({
            "error": "id and category are required"
        }), 400

    conn = get_connection()

    # Check whether skill_category column exists
    if not column_exists(
        conn,
        "people",
        "skill_category"
    ):

        conn.execute("""
            ALTER TABLE people
            ADD COLUMN skill_category TEXT
        """)

    # Update category
    conn.execute("""
        UPDATE people
        SET skill_category = ?
        WHERE id = ?
    """, (
        category,
        person_id
    ))

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "id": person_id,
        "category": category
    })


# ================= CHECK COLUMN =================

def column_exists(conn, table, column):

    columns = conn.execute(
        f"PRAGMA table_info({table})"
    ).fetchall()

    return any(
        row["name"] == column
        for row in columns
    )


# ================= HEALTH CHECK =================

@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "status": "API is running",
        "people_endpoint": "/people",
        "update_endpoint": "/update-category"
    })


# ================= RUN SERVER =================

if __name__ == "__main__":

    print("----------------------------------")
    print("ConsultBae People API")
    print("----------------------------------")
    print("Database:", DB_PATH)
    print("API URL: http://127.0.0.1:5001")
    print("People API: http://127.0.0.1:5001/people")
    print("----------------------------------")

    app.run(
        host="127.0.0.1",
        port=5001,
        debug=True
    )