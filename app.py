from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = "leavegiven"

def get_db_connection():
    conn = sqlite3.connect("leave.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/faculty-login", methods=["GET", "POST"])
def faculty_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        db = get_db_connection()
        faculty = db.execute("SELECT * FROM faculty WHERE username=? AND password=?", (username, password)).fetchone()
        db.close()
        if faculty:
            session["faculty_logged_in"] = True
            return redirect(url_for("faculty"))
        return render_template("faculty_login.html", error="Invalid credentials")
    return render_template("faculty_login.html")

@app.route("/student-register", methods=["GET", "POST"])
def student_register():
    if request.method == "POST":
        roll_no = request.form["roll_no"]
        name = request.form["name"]
        password = request.form["password"]

        db = get_db_connection()

        existing = db.execute(
            "SELECT * FROM students WHERE roll_no=?",
            (roll_no,)
        ).fetchone()

        if existing:
            db.close()
            return render_template("student_register.html", error="User already exists")

        db.execute(
            "INSERT INTO students (roll_no, name, password) VALUES (?, ?, ?)",
            (roll_no, name, password)
        )
        db.commit()
        db.close()

        return render_template("student_register.html", success="Registered successfully!")

    return render_template("student_register.html")

@app.route('/apply-leave', methods=['GET', 'POST'])
def apply_leave():
    if not session.get("student_logged_in"):
        return redirect(url_for("student_login"))
    if request.method == 'POST':
        roll_no = session["student_roll"]
        name = session["student_name"]
        from_date = request.form['from_date']
        to_date = request.form['to_date']
        reason = request.form['reason']
        if from_date > to_date:
            return "Error: From date cannot be after To date"
        
        db = get_db_connection()
        # FIXED: Use '?' for SQLite and match the table columns exactly
        db.execute("""
INSERT INTO leave_requests (roll_no, student_name, from_date, to_date, reason, status) 
VALUES (?, ?, ?, ?, ?, ?)
""", (roll_no, name, from_date, to_date, reason, 'Pending'))
        db.commit()
        db.close()
        return redirect(url_for('student_dashboard'))
    return render_template('student.html')

@app.route("/student-login", methods=["GET", "POST"])
def student_login():
    if request.method == "POST":
        roll_no = request.form["roll_no"]
        password = request.form["password"]

        db = get_db_connection()
        student = db.execute(
            "SELECT * FROM students WHERE roll_no=? AND password=?",
            (roll_no, password)
        ).fetchone()
        db.close()

        if student:
            session["student_logged_in"] = True
            session["student_roll"] = roll_no
            session["student_name"] = student["name"]
            return redirect(url_for("student_dashboard"))

        return render_template("student_login.html", error="Invalid credentials")

    return render_template("student_login.html")

@app.route("/student-dashboard")
def student_dashboard():
    if not session.get("student_logged_in"):
        return redirect(url_for("student_login"))

    return render_template("student_dashboard.html", name=session["student_name"])

@app.route("/faculty")
def faculty():
    if not session.get("faculty_logged_in"):
        return redirect(url_for("faculty_login"))
    db = get_db_connection()
    leaves = db.execute("SELECT * FROM leave_requests ORDER BY id DESC").fetchall()
    db.close()
    return render_template("faculty.html", leaves=leaves)

@app.route("/update_status/<int:id>/<string:status>")
def update_status(id, status):
    if not session.get("faculty_logged_in"):
        return redirect(url_for("faculty_login"))
    db = get_db_connection()
    db.execute("UPDATE leave_requests SET status=? WHERE id=?", (status, id))
    db.commit()
    db.close()
    return redirect(url_for("faculty"))

@app.route("/status")
def status():
    if not session.get("student_logged_in"):
        return redirect(url_for("student_login"))

    roll_no = session["student_roll"]

    db = get_db_connection()
    leaves = db.execute(
        "SELECT * FROM leave_requests WHERE roll_no=? ORDER BY id DESC",
        (roll_no,)
    ).fetchall()
    db.close()

    return render_template("status.html", leaves=leaves)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True, port=8080)