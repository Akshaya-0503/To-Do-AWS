import os
import time
import pymysql
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)  # Allow frontend origin; tighten in production

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "todo_user"),
    "password": os.getenv("DB_PASSWORD", "StrongPass123!"),
    "database": os.getenv("DB_NAME", "todo_db"),
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": True,
}


def get_conn(retries=5, delay=3):
    """Retry DB connection so Flask doesn't crash before MySQL is ready."""
    for attempt in range(retries):
        try:
            return pymysql.connect(**DB_CONFIG)
        except pymysql.MySQLError as e:
            print(f"DB connection attempt {attempt + 1} failed: {e}")
            time.sleep(delay)
    raise RuntimeError("Could not connect to MySQL after retries")


@app.route("/tasks", methods=["GET"])
def get_tasks():
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM tasks ORDER BY created_at DESC")
            tasks = cur.fetchall()
        return jsonify(tasks), 200
    finally:
        conn.close()


@app.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json() or {}
    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()
    if not title:
        return jsonify({"error": "title is required"}), 400

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO tasks (title, description, status) VALUES (%s, %s, 'pending')",
                (title, description),
            )
            new_id = cur.lastrowid
            cur.execute("SELECT * FROM tasks WHERE id = %s", (new_id,))
            task = cur.fetchone()
        return jsonify(task), 201
    finally:
        conn.close()


@app.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    data = request.get_json() or {}
    fields, values = [], []

    if "title" in data:
        fields.append("title = %s")
        values.append(data["title"].strip())
    if "description" in data:
        fields.append("description = %s")
        values.append(data["description"].strip())
    if "status" in data:
        if data["status"] not in ("pending", "completed"):
            return jsonify({"error": "invalid status"}), 400
        fields.append("status = %s")
        values.append(data["status"])

    if not fields:
        return jsonify({"error": "no fields to update"}), 400

    values.append(task_id)
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(f"UPDATE tasks SET {', '.join(fields)} WHERE id = %s", values)
            cur.execute("SELECT * FROM tasks WHERE id = %s", (task_id,))
            task = cur.fetchone()
            if not task:
                return jsonify({"error": "task not found"}), 404
        return jsonify(task), 200
    finally:
        conn.close()


@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
            if cur.rowcount == 0:
                return jsonify({"error": "task not found"}), 404
        return jsonify({"message": "deleted"}), 200
    finally:
        conn.close()


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)