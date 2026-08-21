import os
import time
import mysql.connector
from mysql.connector import Error
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key")

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "db"),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", "rootpass"),
    "database": os.environ.get("DB_NAME", "employees_db"),
    "port": int(os.environ.get("DB_PORT", 3306)),
}


def get_connection(retries=10, delay=3):
    """Retry connecting to MySQL since the DB container may not be ready yet."""
    last_error = None
    for attempt in range(retries):
        try:
            return mysql.connector.connect(**DB_CONFIG)
        except Error as e:
            last_error = e
            print(f"[DB] Connection attempt {attempt + 1}/{retries} failed: {e}")
            time.sleep(delay)
    raise last_error


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS employees (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            role VARCHAR(100) NOT NULL,
            status VARCHAR(50) DEFAULT 'active'
        )
        """
    )
    conn.commit()
    cursor.close()
    conn.close()


@app.route("/")
def index():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM employees ORDER BY id DESC")
    employees = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("index.html", employees=employees)


@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        name = request.form["name"]
        role = request.form["role"]
        status = request.form.get("status", "active")

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO employees (name, role, status) VALUES (%s, %s, %s)",
            (name, role, status),
        )
        conn.commit()
        cursor.close()
        conn.close()

        flash("Employee added successfully!")
        return redirect(url_for("index"))

    return render_template("add.html")


@app.route("/edit/<int:emp_id>", methods=["GET", "POST"])
def edit(emp_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form["name"]
        role = request.form["role"]
        status = request.form.get("status", "active")

        cursor.execute(
            "UPDATE employees SET name=%s, role=%s, status=%s WHERE id=%s",
            (name, role, status, emp_id),
        )
        conn.commit()
        cursor.close()
        conn.close()

        flash("Employee updated successfully!")
        return redirect(url_for("index"))

    cursor.execute("SELECT * FROM employees WHERE id=%s", (emp_id,))
    employee = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template("edit.html", employee=employee)


@app.route("/delete/<int:emp_id>")
def delete(emp_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM employees WHERE id=%s", (emp_id,))
    conn.commit()
    cursor.close()
    conn.close()

    flash("Employee deleted successfully!")
    return redirect(url_for("index"))


@app.route("/health")
def health():
    """Used by Jenkins/Docker for smoke tests and healthchecks."""
    try:
        conn = get_connection(retries=1)
        conn.close()
        return {"status": "ok", "db": "connected"}, 200
    except Exception as e:
        return {"status": "error", "db": str(e)}, 503


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=False)
