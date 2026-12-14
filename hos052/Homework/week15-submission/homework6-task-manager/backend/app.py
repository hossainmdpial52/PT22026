# app.py
# Flask REST API for the Task Management System

import logging
import os
import time

import mysql.connector
from flask import Flask, jsonify, request

app = Flask(__name__)

# Print log messages to the console so "docker logs" can show them
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("task-backend")

# Read the database settings from environment variables (set in docker-compose.yml)
DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "db"),
    "user": os.environ.get("DB_USER"),
    "password": os.environ.get("DB_PASSWORD"),
    "database": os.environ.get("DB_NAME"),
}


def get_connection(retries=1, delay=2):
    """Open a MySQL connection. Retry a few times if the database is still starting."""
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            return mysql.connector.connect(**DB_CONFIG)
        except mysql.connector.Error as error:
            last_error = error
            logger.warning(
                "Database not ready (attempt %s of %s): %s", attempt, retries, error
            )
            if attempt < retries:
                time.sleep(delay)
    raise last_error


def init_db():
    """Create the tasks table if it does not exist yet."""
    conn = get_connection(retries=20, delay=3)
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(200) NOT NULL,
                description TEXT,
                completed BOOLEAN NOT NULL DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()
        cursor.close()
        logger.info("Database is ready, tasks table checked.")
    finally:
        conn.close()


def row_to_task(row):
    """Convert a database row into a dictionary that can be sent as JSON."""
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"] or "",
        "completed": bool(row["completed"]),
        "created_at": row["created_at"].strftime("%Y-%m-%d %H:%M:%S"),
    }


def fetch_task(cursor, task_id):
    """Load one task by id. Return None if it does not exist."""
    cursor.execute(
        "SELECT id, title, description, completed, created_at FROM tasks WHERE id = %s",
        (task_id,),
    )
    row = cursor.fetchone()
    return row_to_task(row) if row else None


@app.errorhandler(mysql.connector.Error)
def handle_database_error(error):
    logger.error("Database error: %s", error)
    return jsonify({"error": "Database error. Please try again."}), 500


@app.route("/api/health")
def health():
    """Check that the API can talk to the database."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        cursor.close()
        conn.close()
        return jsonify({"status": "ok", "database": "connected"})
    except mysql.connector.Error as error:
        logger.error("Health check failed: %s", error)
        return jsonify({"status": "error", "database": "unreachable"}), 503


@app.route("/api/tasks", methods=["GET"])
def list_tasks():
    """Return all tasks, newest first."""
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, title, description, completed, created_at "
            "FROM tasks ORDER BY id DESC"
        )
        tasks = [row_to_task(row) for row in cursor.fetchall()]
        cursor.close()
        logger.info("Listed %s tasks", len(tasks))
        return jsonify(tasks)
    finally:
        conn.close()


@app.route("/api/tasks", methods=["POST"])
def create_task():
    """Create a new task from JSON: {"title": "...", "description": "..."}."""
    payload = request.get_json(silent=True) or {}
    title = str(payload.get("title", "")).strip()
    description = str(payload.get("description", "")).strip()

    if not title:
        return jsonify({"error": "Title is required."}), 400
    if len(title) > 200:
        return jsonify({"error": "Title must be 200 characters or less."}), 400

    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "INSERT INTO tasks (title, description) VALUES (%s, %s)",
            (title, description),
        )
        conn.commit()
        task = fetch_task(cursor, cursor.lastrowid)
        cursor.close()
        logger.info("Created task %s: %s", task["id"], task["title"])
        return jsonify(task), 201
    finally:
        conn.close()


@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    """Update a task: JSON can contain "completed" (true/false) and/or "title"."""
    payload = request.get_json(silent=True) or {}
    fields = []
    values = []

    if "completed" in payload:
        if not isinstance(payload["completed"], bool):
            return jsonify({"error": "completed must be true or false."}), 400
        fields.append("completed = %s")
        values.append(payload["completed"])

    if "title" in payload:
        title = str(payload["title"]).strip()
        if not title or len(title) > 200:
            return jsonify({"error": "Title must be 1 to 200 characters."}), 400
        fields.append("title = %s")
        values.append(title)

    if not fields:
        return jsonify({"error": "Nothing to update."}), 400

    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "UPDATE tasks SET " + ", ".join(fields) + " WHERE id = %s",
            tuple(values) + (task_id,),
        )
        conn.commit()
        task = fetch_task(cursor, task_id)
        cursor.close()
        if task is None:
            return jsonify({"error": "Task not found."}), 404
        logger.info("Updated task %s", task_id)
        return jsonify(task)
    finally:
        conn.close()


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    """Delete a task by id."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
        conn.commit()
        deleted = cursor.rowcount
        cursor.close()
        if deleted == 0:
            return jsonify({"error": "Task not found."}), 404
        logger.info("Deleted task %s", task_id)
        return jsonify({"message": "Task deleted."})
    finally:
        conn.close()


# Create the table when the application starts
init_db()

if __name__ == "__main__":
    # Listen on all network interfaces so Docker can reach the API
    app.run(host="0.0.0.0", port=5000)