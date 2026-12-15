from flask import Flask, render_template, request, redirect, url_for, flash
from database import init_db, get_db
from engines.request_engine import create_request
from engines.matching_engine import match_technician
from engines.status_engine import update_request_status

app = Flask(__name__)
app.secret_key = "change-this-demo-secret"
init_db()

@app.route("/")
def home():
    db = get_db()
    students = db.execute("SELECT COUNT(*) n FROM students").fetchone()["n"]
    technicians = db.execute("SELECT COUNT(*) n FROM technicians").fetchone()["n"]
    requests_count = db.execute("SELECT COUNT(*) n FROM service_requests").fetchone()["n"]
    pending = db.execute("SELECT COUNT(*) n FROM service_requests WHERE status='Pending'").fetchone()["n"]
    return render_template("index.html", students=students, technicians=technicians,
                           requests_count=requests_count, pending=pending)

@app.route("/student", methods=["GET", "POST"])
def student():
    db = get_db()
    if request.method == "POST":
        student_id = request.form.get("student_id", type=int)
        category = request.form.get("category", "")
        subcategory = request.form.get("subcategory", "")
        description = request.form.get("description", "").strip()
        if not description:
            flash("Please describe the problem.", "error")
        else:
            try:
                rid = create_request(student_id, category, subcategory, description)
                flash(f"Request #{rid} created successfully. You can track it below.", "success")
            except ValueError as e:
                flash(str(e), "error")
        return redirect(url_for("student"))
    students = db.execute("SELECT * FROM students ORDER BY student_id").fetchall()
    history = db.execute("""
        SELECT r.*, s.name student_name, t.name technician_name
        FROM service_requests r JOIN students s ON s.student_id=r.student_id
        LEFT JOIN technicians t ON t.technician_id=r.technician_id
        ORDER BY r.created_at DESC
    """).fetchall()
    return render_template("student.html", students=students, history=history)

@app.route("/admin")
def admin():
    db = get_db()
    students = db.execute("SELECT * FROM students ORDER BY student_id").fetchall()
    technicians = db.execute("SELECT * FROM technicians ORDER BY name").fetchall()
    requests_list = db.execute("""
        SELECT r.*, s.name student_name, s.room_no, t.name technician_name, t.skill
        FROM service_requests r
        JOIN students s ON s.student_id=r.student_id
        LEFT JOIN technicians t ON t.technician_id=r.technician_id
        ORDER BY r.created_at DESC
    """).fetchall()
    return render_template("admin.html", students=students, technicians=technicians,
                           requests_list=requests_list)

@app.post("/admin/assign/<int:request_id>")
def assign(request_id):
    technician_id, message = match_technician(request_id)
    flash(message, "success" if technician_id else "error")
    return redirect(url_for("admin"))

@app.route("/technician")
def technician():
    db = get_db()
    technicians = db.execute("SELECT * FROM technicians ORDER BY name").fetchall()
    selected = request.args.get("technician_id", type=int)
    if selected is None and technicians:
        selected = technicians[0]["technician_id"]
    tasks = []
    if selected:
        tasks = db.execute("""
            SELECT r.*, s.name student_name, s.room_no
            FROM service_requests r JOIN students s ON s.student_id=r.student_id
            WHERE r.technician_id=? ORDER BY r.created_at DESC
        """, (selected,)).fetchall()
    return render_template("technician.html", technicians=technicians, selected=selected, tasks=tasks)

@app.post("/technician/status/<int:request_id>")
def change_status(request_id):
    technician_id = request.form.get("technician_id", type=int)
    status = request.form.get("status", "")
    try:
        update_request_status(request_id, technician_id, status)
        flash("Request status updated.", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("technician", technician_id=technician_id))

@app.route("/about")
def about():
    return render_template("about.html")

if __name__ == "__main__":
    # threaded=True allows Flask's development server to serve concurrent requests.
    app.run(host="127.0.0.1", port=5000, debug=True, threaded=True)
