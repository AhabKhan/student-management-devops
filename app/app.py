import os
import sqlite3
from flask import Flask, g, redirect, render_template, request, url_for


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=False)

    default_db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.db")
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-key"),
        DATABASE=os.environ.get("DATABASE_PATH", default_db_path),
        APP_VERSION=os.environ.get("APP_VERSION", "v1.0"),
    )

    if test_config:
        app.config.update(test_config)

    db_dir = os.path.dirname(app.config["DATABASE"])
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(error=None):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def init_db():
        conn = sqlite3.connect(app.config["DATABASE"])
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                course TEXT NOT NULL,
                semester TEXT NOT NULL
            )
            """
        )
        conn.commit()
        conn.close()

    init_db()

    @app.route("/health")
    def health():
        return {"status": "ok", "version": app.config["APP_VERSION"]}, 200

    # 1. View all students + Add student form
    @app.route("/", methods=["GET"])
    def index():
        db = get_db()
        students = db.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
        edit_id = request.args.get("edit_id", type=int)
        student_to_edit = None
        if edit_id is not None:
            student_to_edit = db.execute(
                "SELECT * FROM students WHERE id = ?", (edit_id,)
            ).fetchone()
        return render_template(
            "index.html",
            students=students,
            student_to_edit=student_to_edit,
            version=app.config["APP_VERSION"],
        )

    # 2. Add a student
    @app.route("/students", methods=["POST"])
    def add_student():
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        course = request.form.get("course", "").strip()
        semester = request.form.get("semester", "").strip()

        if not name or not email or not course or not semester:
            return "All student fields are required.", 400

        db = get_db()
        db.execute(
            "INSERT INTO students (name, email, course, semester) VALUES (?, ?, ?, ?)",
            (name, email, course, semester),
        )
        db.commit()
        return redirect(url_for("index"))

    # 3. Update student information
    @app.route("/students/<int:student_id>/update", methods=["POST"])
    def update_student(student_id):
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        course = request.form.get("course", "").strip()
        semester = request.form.get("semester", "").strip()

        if not name or not email or not course or not semester:
            return "All student fields are required.", 400

        db = get_db()
        cur = db.execute(
            """
            UPDATE students
            SET name = ?, email = ?, course = ?, semester = ?
            WHERE id = ?
            """,
            (name, email, course, semester, student_id),
        )
        db.commit()
        if cur.rowcount == 0:
            return "Student not found.", 404
        return redirect(url_for("index"))

    # 4. Delete a student
    @app.route("/students/<int:student_id>/delete", methods=["POST"])
    def delete_student(student_id):
        db = get_db()
        cur = db.execute("DELETE FROM students WHERE id = ?", (student_id,))
        db.commit()
        if cur.rowcount == 0:
            return "Student not found.", 404
        return redirect(url_for("index"))

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)