"""
Classy by Katie - Nail Salon Booking System
IT234 Introduction to Database : Mini-Project (Flask + SQLite)

รัน:  pip install flask
      python init_db.py      (ครั้งแรก หรือเมื่ออยากรีเซ็ตข้อมูล)
      python app.py          แล้วเปิด http://127.0.0.1:5000
"""
import os
import sqlite3
from datetime import date, datetime

from flask import Flask, flash, redirect, render_template, request, url_for

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")   # ใช้ path เต็ม เพื่อให้รันบน PythonAnywhere ได้

app = Flask(__name__)
app.secret_key = "it234-classy-by-katie"

POSITIONS = ["Nail Technician", "Senior Technician", "Manager"]
CATEGORIES = ["Manicure", "Pedicure", "Gel", "Extension", "Nail Art", "Spa"]
BOOKING_TYPES = ["Booking", "Walk-in"]
STATUSES = ["Booked", "Completed", "Cancelled", "No-show"]
METHODS = ["Cash", "PromptPay", "Credit Card"]


# ---------------------------------------------------------------- DB helpers
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")      # SQLite ปิด FK ไว้เป็นค่าเริ่มต้น ต้องเปิดทุกครั้ง
    return conn


def query(sql, args=(), one=False):
    conn = get_db()
    rows = conn.execute(sql, args).fetchall()
    conn.close()
    return (rows[0] if rows else None) if one else rows


def execute(sql, args=()):
    """รันคำสั่ง INSERT/UPDATE/DELETE คืนค่า (สำเร็จ?, ข้อความ error)"""
    conn = get_db()
    try:
        conn.execute(sql, args)
        conn.commit()
        return True, None
    except sqlite3.IntegrityError as e:
        return False, translate_error(str(e))
    finally:
        conn.close()


def translate_error(msg):
    if "FOREIGN KEY" in msg:
        return "ลบไม่ได้ เพราะข้อมูลนี้ถูกใช้อยู่ในตารางอื่น (Foreign Key)"
    if "UNIQUE" in msg:
        if "Appointments.staff_id" in msg:
            return "ช่างคนนี้มีคิวในวันและเวลานี้แล้ว"
        if "Payments.appointment_id" in msg:
            return "นัดหมายนี้ชำระเงินไปแล้ว"
        return "ข้อมูลซ้ำกับที่มีอยู่แล้ว (UNIQUE): " + msg.split(":")[-1].strip()
    if "NOT NULL" in msg:
        return "กรุณากรอกข้อมูลที่จำเป็นให้ครบ"
    if "CHECK" in msg:
        return "ค่าที่กรอกไม่ถูกต้องตามเงื่อนไข (CHECK)"
    return msg


def blank_to_none(value):
    value = (value or "").strip()
    return value or None


@app.template_filter("baht")
def baht(value):
    return "{:,.0f}".format(value or 0)


# ---------------------------------------------------------------- Dashboard
@app.route("/")
def dashboard():
    today = date.today().isoformat()
    stats = {
        "customers": query("SELECT COUNT(*) c FROM Customers", one=True)["c"],
        "staff": query("SELECT COUNT(*) c FROM Staff WHERE is_active = 1", one=True)["c"],
        "services": query("SELECT COUNT(*) c FROM Services", one=True)["c"],
        "appointments": query("SELECT COUNT(*) c FROM Appointments", one=True)["c"],
        "booked": query("SELECT COUNT(*) c FROM Appointments WHERE status = 'Booked'", one=True)["c"],
        "revenue": query("SELECT IFNULL(SUM(amount),0) s FROM Payments", one=True)["s"],
    }

    # JOIN 3 ตาราง : รายได้แยกตามหมวดบริการ
    by_category = query("""
        SELECT s.category, COUNT(p.payment_id) AS jobs, SUM(p.amount) AS revenue
        FROM Payments p
        JOIN Appointments a ON p.appointment_id = a.appointment_id
        JOIN Services s     ON a.service_id     = s.service_id
        GROUP BY s.category
        ORDER BY revenue DESC
    """)
    max_rev = max([r["revenue"] for r in by_category] or [1])

    # JOIN 3 ตาราง (LEFT JOIN) : ผลงานช่างและค่าคอมมิชชัน
    staff_perf = query("""
        SELECT st.staff_id, st.nickname, st.position, st.commission_rate,
               COUNT(p.payment_id)                         AS jobs,
               IFNULL(SUM(p.amount), 0)                    AS revenue,
               IFNULL(SUM(p.amount), 0) * st.commission_rate AS commission
        FROM Staff st
        LEFT JOIN Appointments a ON a.staff_id = st.staff_id AND a.status = 'Completed'
        LEFT JOIN Payments p     ON p.appointment_id = a.appointment_id
        WHERE st.is_active = 1
        GROUP BY st.staff_id
        ORDER BY revenue DESC
    """)

    # JOIN 4 ตาราง : คิวที่กำลังจะมาถึง
    upcoming = query("""
        SELECT a.appointment_id, a.appointment_date, a.start_time, a.booking_type,
               c.full_name AS customer, st.nickname AS staff, s.service_name
        FROM Appointments a
        JOIN Customers c ON a.customer_id = c.customer_id
        JOIN Staff st    ON a.staff_id    = st.staff_id
        JOIN Services s  ON a.service_id  = s.service_id
        WHERE a.status = 'Booked'
        ORDER BY a.appointment_date, a.start_time
        LIMIT 8
    """)
    return render_template("dashboard.html", stats=stats, by_category=by_category,
                           max_rev=max_rev, staff_perf=staff_perf, upcoming=upcoming, today=today)


# ---------------------------------------------------------------- Appointments (ตารางหลัก)
def appointment_form_data():
    return {
        "customers": query("SELECT customer_id, full_name, phone FROM Customers ORDER BY full_name"),
        "staff": query("SELECT staff_id, nickname, full_name FROM Staff WHERE is_active = 1 ORDER BY staff_id"),
        "services": query("SELECT service_id, service_name, price, duration_min FROM Services ORDER BY category, price"),
        "booking_types": BOOKING_TYPES,
        "statuses": STATUSES,
    }


def appointment_values(f):
    return (f.get("customer_id"), f.get("staff_id"), f.get("service_id"),
            blank_to_none(f.get("appointment_date")), blank_to_none(f.get("start_time")),
            f.get("booking_type"), f.get("status"), blank_to_none(f.get("note")))


@app.route("/appointments")
def appointments():
    status = request.args.get("status", "")
    q = request.args.get("q", "").strip()
    sql = """
        SELECT a.*, c.full_name AS customer, c.phone, st.nickname AS staff,
               s.service_name, s.price, p.payment_id, p.amount
        FROM Appointments a
        JOIN Customers c ON a.customer_id = c.customer_id
        JOIN Staff st    ON a.staff_id    = st.staff_id
        JOIN Services s  ON a.service_id  = s.service_id
        LEFT JOIN Payments p ON p.appointment_id = a.appointment_id
        WHERE 1 = 1
    """
    args = []
    if status:
        sql += " AND a.status = ?"
        args.append(status)
    if q:
        sql += " AND (c.full_name LIKE ? OR c.phone LIKE ? OR s.service_name LIKE ?)"
        args += [f"%{q}%"] * 3
    sql += " ORDER BY a.appointment_date DESC, a.start_time DESC"
    rows = query(sql, args)
    return render_template("appointments.html", rows=rows, statuses=STATUSES, status=status, q=q)


@app.route("/appointments/add", methods=["GET", "POST"])
def appointment_add():
    if request.method == "POST":
        ok, err = execute("""
            INSERT INTO Appointments (customer_id, staff_id, service_id, appointment_date,
                                      start_time, booking_type, status, note)
            VALUES (?,?,?,?,?,?,?,?)""", appointment_values(request.form))
        if ok:
            flash("เพิ่มนัดหมายเรียบร้อย", "success")
            return redirect(url_for("appointments"))
        flash(err, "error")
    return render_template("appointment_form.html", item=request.form or None,
                           title="เพิ่มนัดหมาย", **appointment_form_data())


@app.route("/appointments/<int:id>/edit", methods=["GET", "POST"])
def appointment_edit(id):
    item = query("SELECT * FROM Appointments WHERE appointment_id = ?", (id,), one=True)
    if item is None:
        flash("ไม่พบนัดหมาย", "error")
        return redirect(url_for("appointments"))
    if request.method == "POST":
        ok, err = execute("""
            UPDATE Appointments SET customer_id=?, staff_id=?, service_id=?, appointment_date=?,
                   start_time=?, booking_type=?, status=?, note=?
            WHERE appointment_id = ?""", appointment_values(request.form) + (id,))
        if ok:
            flash(f"แก้ไขนัดหมาย #{id} เรียบร้อย", "success")
            return redirect(url_for("appointments"))
        flash(err, "error")
        item = request.form
    return render_template("appointment_form.html", item=item, title=f"แก้ไขนัดหมาย #{id}",
                           **appointment_form_data())


@app.route("/appointments/<int:id>/delete", methods=["POST"])
def appointment_delete(id):
    ok, err = execute("DELETE FROM Appointments WHERE appointment_id = ?", (id,))
    flash(f"ลบนัดหมาย #{id} แล้ว (ข้อมูลการชำระเงินที่ผูกอยู่ถูกลบตามด้วย CASCADE)" if ok else err,
          "success" if ok else "error")
    return redirect(url_for("appointments"))


# ---------------------------------------------------------------- Customers
def customer_values(f):
    return (blank_to_none(f.get("full_name")), blank_to_none(f.get("phone")),
            blank_to_none(f.get("email")), blank_to_none(f.get("birth_date")), blank_to_none(f.get("note")))


@app.route("/customers")
def customers():
    q = request.args.get("q", "").strip()
    rows = query("""
        SELECT c.*, COUNT(a.appointment_id) AS visits, MAX(a.appointment_date) AS last_visit
        FROM Customers c
        LEFT JOIN Appointments a ON a.customer_id = c.customer_id
        WHERE c.full_name LIKE ? OR c.phone LIKE ?
        GROUP BY c.customer_id
        ORDER BY c.customer_id DESC
    """, (f"%{q}%", f"%{q}%"))
    return render_template("customers.html", rows=rows, q=q)


@app.route("/customers/<int:id>")
def customer_detail(id):
    c = query("SELECT * FROM Customers WHERE customer_id = ?", (id,), one=True)
    if c is None:
        return redirect(url_for("customers"))
    history = query("""
        SELECT a.appointment_date, a.start_time, a.status, s.service_name,
               st.nickname AS staff, p.amount, p.method
        FROM Appointments a
        JOIN Services s  ON a.service_id = s.service_id
        JOIN Staff st    ON a.staff_id   = st.staff_id
        LEFT JOIN Payments p ON p.appointment_id = a.appointment_id
        WHERE a.customer_id = ?
        ORDER BY a.appointment_date DESC
    """, (id,))
    total = sum(h["amount"] or 0 for h in history)
    return render_template("customer_detail.html", c=c, history=history, total=total)


@app.route("/customers/add", methods=["GET", "POST"])
def customer_add():
    if request.method == "POST":
        ok, err = execute("INSERT INTO Customers (full_name, phone, email, birth_date, note) VALUES (?,?,?,?,?)",
                          customer_values(request.form))
        if ok:
            flash("เพิ่มลูกค้าเรียบร้อย", "success")
            return redirect(url_for("customers"))
        flash(err, "error")
    return render_template("customer_form.html", item=request.form or None, title="เพิ่มลูกค้า")


@app.route("/customers/<int:id>/edit", methods=["GET", "POST"])
def customer_edit(id):
    item = query("SELECT * FROM Customers WHERE customer_id = ?", (id,), one=True)
    if request.method == "POST":
        ok, err = execute("UPDATE Customers SET full_name=?, phone=?, email=?, birth_date=?, note=?"
                          " WHERE customer_id=?", customer_values(request.form) + (id,))
        if ok:
            flash("แก้ไขข้อมูลลูกค้าเรียบร้อย", "success")
            return redirect(url_for("customers"))
        flash(err, "error")
        item = request.form
    return render_template("customer_form.html", item=item, title="แก้ไขข้อมูลลูกค้า")


@app.route("/customers/<int:id>/delete", methods=["POST"])
def customer_delete(id):
    ok, err = execute("DELETE FROM Customers WHERE customer_id = ?", (id,))
    flash("ลบลูกค้าแล้ว" if ok else err + " — ลูกค้าคนนี้มีประวัตินัดหมายอยู่", "success" if ok else "error")
    return redirect(url_for("customers"))


# ---------------------------------------------------------------- Staff
def staff_values(f):
    return (blank_to_none(f.get("full_name")), blank_to_none(f.get("nickname")), blank_to_none(f.get("phone")),
            f.get("position"), f.get("commission_rate") or 0.10, blank_to_none(f.get("hire_date")),
            1 if f.get("is_active") else 0)


@app.route("/staff")
def staff():
    rows = query("""
        SELECT st.*, COUNT(a.appointment_id) AS total_jobs
        FROM Staff st LEFT JOIN Appointments a ON a.staff_id = st.staff_id
        GROUP BY st.staff_id ORDER BY st.staff_id
    """)
    return render_template("staff.html", rows=rows)


@app.route("/staff/add", methods=["GET", "POST"])
def staff_add():
    if request.method == "POST":
        ok, err = execute("INSERT INTO Staff (full_name, nickname, phone, position, commission_rate, hire_date,"
                          " is_active) VALUES (?,?,?,?,?,?,?)", staff_values(request.form))
        if ok:
            flash("เพิ่มช่างเรียบร้อย", "success")
            return redirect(url_for("staff"))
        flash(err, "error")
    return render_template("staff_form.html", item=request.form or None, title="เพิ่มช่าง", positions=POSITIONS)


@app.route("/staff/<int:id>/edit", methods=["GET", "POST"])
def staff_edit(id):
    item = query("SELECT * FROM Staff WHERE staff_id = ?", (id,), one=True)
    if request.method == "POST":
        ok, err = execute("UPDATE Staff SET full_name=?, nickname=?, phone=?, position=?, commission_rate=?,"
                          " hire_date=?, is_active=? WHERE staff_id=?", staff_values(request.form) + (id,))
        if ok:
            flash("แก้ไขข้อมูลช่างเรียบร้อย", "success")
            return redirect(url_for("staff"))
        flash(err, "error")
        item = request.form
    return render_template("staff_form.html", item=item, title="แก้ไขข้อมูลช่าง", positions=POSITIONS)


@app.route("/staff/<int:id>/delete", methods=["POST"])
def staff_delete(id):
    ok, err = execute("DELETE FROM Staff WHERE staff_id = ?", (id,))
    flash("ลบช่างแล้ว" if ok else err + " — แนะนำให้ปรับสถานะเป็น 'ไม่ได้ทำงาน' แทน",
          "success" if ok else "error")
    return redirect(url_for("staff"))


# ---------------------------------------------------------------- Services
def service_values(f):
    return (blank_to_none(f.get("service_name")), f.get("category"), f.get("duration_min"),
            f.get("price"), blank_to_none(f.get("description")))


@app.route("/services")
def services():
    rows = query("""
        SELECT s.*, COUNT(a.appointment_id) AS times_booked
        FROM Services s LEFT JOIN Appointments a ON a.service_id = s.service_id
        GROUP BY s.service_id ORDER BY s.category, s.price
    """)
    return render_template("services.html", rows=rows)


@app.route("/services/add", methods=["GET", "POST"])
def service_add():
    if request.method == "POST":
        ok, err = execute("INSERT INTO Services (service_name, category, duration_min, price, description)"
                          " VALUES (?,?,?,?,?)", service_values(request.form))
        if ok:
            flash("เพิ่มบริการเรียบร้อย", "success")
            return redirect(url_for("services"))
        flash(err, "error")
    return render_template("service_form.html", item=request.form or None, title="เพิ่มบริการ",
                           categories=CATEGORIES)


@app.route("/services/<int:id>/edit", methods=["GET", "POST"])
def service_edit(id):
    item = query("SELECT * FROM Services WHERE service_id = ?", (id,), one=True)
    if request.method == "POST":
        ok, err = execute("UPDATE Services SET service_name=?, category=?, duration_min=?, price=?, description=?"
                          " WHERE service_id=?", service_values(request.form) + (id,))
        if ok:
            flash("แก้ไขบริการเรียบร้อย", "success")
            return redirect(url_for("services"))
        flash(err, "error")
        item = request.form
    return render_template("service_form.html", item=item, title="แก้ไขบริการ", categories=CATEGORIES)


@app.route("/services/<int:id>/delete", methods=["POST"])
def service_delete(id):
    ok, err = execute("DELETE FROM Services WHERE service_id = ?", (id,))
    flash("ลบบริการแล้ว" if ok else err, "success" if ok else "error")
    return redirect(url_for("services"))


# ---------------------------------------------------------------- Payments
@app.route("/payments")
def payments():
    rows = query("""
        SELECT p.*, a.appointment_date, c.full_name AS customer, s.service_name, st.nickname AS staff
        FROM Payments p
        JOIN Appointments a ON p.appointment_id = a.appointment_id
        JOIN Customers c    ON a.customer_id    = c.customer_id
        JOIN Services s     ON a.service_id     = s.service_id
        JOIN Staff st       ON a.staff_id       = st.staff_id
        ORDER BY p.paid_at DESC
    """)
    total = sum(r["amount"] for r in rows)
    return render_template("payments.html", rows=rows, total=total)


def unpaid_appointments(include_id=None):
    return query("""
        SELECT a.appointment_id, a.appointment_date, c.full_name AS customer, s.service_name, s.price
        FROM Appointments a
        JOIN Customers c ON a.customer_id = c.customer_id
        JOIN Services s  ON a.service_id  = s.service_id
        LEFT JOIN Payments p ON p.appointment_id = a.appointment_id
        WHERE (p.payment_id IS NULL AND a.status IN ('Booked', 'Completed')) OR a.appointment_id = ?
        ORDER BY a.appointment_date
    """, (include_id or 0,))


def payment_values(f):
    price = query("SELECT s.price FROM Appointments a JOIN Services s ON a.service_id = s.service_id"
                  " WHERE a.appointment_id = ?", (f.get("appointment_id"),), one=True)
    discount = float(f.get("discount") or 0)
    amount = (price["price"] if price else 0) - discount      # คำนวณยอดจากราคาบริการจริง
    paid_at = (f.get("paid_at") or datetime.now().strftime("%Y-%m-%dT%H:%M")).replace("T", " ")
    return (f.get("appointment_id"), amount, discount, f.get("method"), paid_at)


@app.route("/payments/add", methods=["GET", "POST"])
def payment_add():
    if request.method == "POST":
        values = payment_values(request.form)
        if values[1] < 0:
            flash("ส่วนลดมากกว่าราคาบริการ", "error")
        else:
            ok, err = execute("INSERT INTO Payments (appointment_id, amount, discount, method, paid_at)"
                              " VALUES (?,?,?,?,?)", values)
            if ok:
                # ชำระเงินแล้ว => ปรับสถานะนัดหมายเป็น Completed อัตโนมัติ
                execute("UPDATE Appointments SET status='Completed' WHERE appointment_id=?", (values[0],))
                flash("บันทึกการชำระเงินเรียบร้อย", "success")
                return redirect(url_for("payments"))
            flash(err, "error")
    preselect = request.args.get("appointment_id", type=int)
    return render_template("payment_form.html", item=request.form or {"appointment_id": preselect},
                           title="บันทึกการชำระเงิน", appts=unpaid_appointments(), methods=METHODS)


@app.route("/payments/<int:id>/edit", methods=["GET", "POST"])
def payment_edit(id):
    item = query("SELECT * FROM Payments WHERE payment_id = ?", (id,), one=True)
    if request.method == "POST":
        values = payment_values(request.form)
        ok, err = execute("UPDATE Payments SET appointment_id=?, amount=?, discount=?, method=?, paid_at=?"
                          " WHERE payment_id=?", values + (id,))
        if ok:
            flash("แก้ไขการชำระเงินเรียบร้อย", "success")
            return redirect(url_for("payments"))
        flash(err, "error")
        item = request.form
    return render_template("payment_form.html", item=item, title=f"แก้ไขการชำระเงิน #{id}",
                           appts=unpaid_appointments(item["appointment_id"]), methods=METHODS)


@app.route("/payments/<int:id>/delete", methods=["POST"])
def payment_delete(id):
    ok, err = execute("DELETE FROM Payments WHERE payment_id = ?", (id,))
    flash("ลบรายการชำระเงินแล้ว" if ok else err, "success" if ok else "error")
    return redirect(url_for("payments"))


if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        import init_db
        init_db.init_db()
    app.run(debug=True)
