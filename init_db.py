"""
init_db.py  -  สร้างฐานข้อมูล database.db ใหม่ พร้อมใส่ Mock Data
รัน:  python init_db.py
"""
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")

customers = [
    # full_name, phone, email, birth_date, note
    ("ณัฐธิดา ศรีสุข", "0812345601", "natthida@gmail.com", "2001-03-14", "ชอบสีโทนนู้ด"),
    ("พิมพ์ชนก วงศ์ไทย", "0812345602", "pimchanok.w@gmail.com", "1998-07-22", None),
    ("กมลวรรณ ทองดี", "0812345603", None, "2003-11-02", "แพ้น้ำยาล้างเล็บกลิ่นแรง"),
    ("ศิริพร มีสุข", "0812345604", "siriporn.m@hotmail.com", None, None),
    ("ธนพร แสงทอง", "0812345605", "thanaporn@gmail.com", "1995-01-30", "ลูกค้าประจำ"),
    ("อารียา บุญมา", "0812345606", None, "2000-05-18", None),
    ("ปวีณา จันทร์เพ็ญ", "0812345607", "paweena.j@gmail.com", "1999-09-09", "ชอบลายมินิมอล"),
    ("ชลธิชา รุ่งเรือง", "0812345608", "chonticha@yahoo.com", None, None),
    ("วรรณวิสา คงมั่น", "0812345609", None, "2002-12-25", "เล็บบาง ไม่ตะไบแรง"),
    ("สุภาวดี ใจงาม", "0812345610", "supawadee.j@gmail.com", "1997-04-04", None),
    ("เบญจมาศ พรหมมา", "0812345611", "benjamas.p@gmail.com", "2004-08-15", None),
    ("ภัทราภรณ์ อินทร์แก้ว", "0812345612", None, None, "Walk-in บ่อย"),
]

staff = [
    # full_name, nickname, phone, position, commission_rate, hire_date, is_active
    ("แคทลียา สุขสวัสดิ์", "Katie", "0891110001", "Manager", 0.20, "2022-01-10", 1),
    ("มณีรัตน์ ทองคำ", "มิ้นท์", "0891110002", "Senior Technician", 0.15, "2022-03-01", 1),
    ("จันทร์จิรา ประเสริฐ", "จันทร์", "0891110003", "Senior Technician", 0.15, "2022-06-15", 1),
    ("กัญญารัตน์ ศรีวงศ์", "แก้ม", "0891110004", "Nail Technician", 0.10, "2023-02-01", 1),
    ("นภัสสร บุญเรือง", "น้ำฝน", "0891110005", "Nail Technician", 0.10, "2023-05-20", 1),
    ("ปิยะนุช แก้วมณี", "ปุ้ย", "0891110006", "Nail Technician", 0.10, "2023-09-01", 1),
    ("รัตนาภรณ์ วิเศษ", "เฟิร์น", "0891110007", "Nail Technician", 0.12, "2024-01-15", 1),
    ("สุนิสา ชัยมงคล", "ส้ม", "0891110008", "Nail Technician", 0.10, "2024-04-01", 1),
    ("อัญชลี พงษ์ไพร", "อัญ", "0891110009", "Nail Technician", 0.10, "2024-08-10", 1),
    ("ธิดารัตน์ นาคสวัสดิ์", "ดาว", "0891110010", "Nail Technician", 0.10, "2025-02-01", 0),
]

services = [
    # service_name, category, duration_min, price, description
    ("ทำเล็บมือพื้นฐาน", "Manicure", 45, 250, "ตัด ตะไบ ดันหนัง ทาสีธรรมดา"),
    ("ทำเล็บเท้าพื้นฐาน", "Pedicure", 60, 300, "ตัด ตะไบ ขัดส้นเท้า ทาสีธรรมดา"),
    ("ทาสีเจลมือ", "Gel", 60, 450, "สีเจลพื้น 1 สี อยู่ได้ 3-4 สัปดาห์"),
    ("ทาสีเจลเท้า", "Gel", 60, 500, "สีเจลพื้น 1 สี สำหรับเล็บเท้า"),
    ("ต่อเล็บ PVC", "Extension", 90, 800, "ต่อเล็บ PVC พร้อมทาสีเจล"),
    ("ต่อเล็บอะคริลิก", "Extension", 120, 1200, "ต่อเล็บอะคริลิก ทรงตามสั่ง"),
    ("เพ้นท์ลายมินิมอล", "Nail Art", 30, 150, "ลายเส้น จุด หัวใจ ต่อ 10 นิ้ว"),
    ("ติดอะไหล่/คริสตัล", "Nail Art", 30, 200, "ติดอะไหล่ คริสตัล ต่อชุด"),
    ("ลายแมวตา (Cat Eye)", "Nail Art", 45, 350, "สีเจลแม่เหล็กลายแมวตา"),
    ("สปามือ", "Spa", 30, 350, "สครับ มาสก์ นวดมือ"),
    ("สปาเท้า", "Spa", 45, 450, "แช่เท้า สครับ มาสก์ นวดเท้า"),
    ("ถอดเจล/ถอดเล็บต่อ", "Manicure", 30, 150, "ถอดสีเจลหรือเล็บต่อเดิมอย่างถนอมเล็บ"),
]

# customer_id, staff_id, service_id, date, time, booking_type, status, note
appointments = [
    (1, 2, 3, "2026-11-20", "10:00", "Booking", "Completed", None),
    (2, 3, 5, "2026-11-20", "11:00", "Booking", "Completed", "ทรงอัลมอนด์"),
    (3, 4, 1, "2026-11-20", "13:00", "Walk-in", "Completed", None),
    (5, 1, 6, "2026-11-21", "10:00", "Booking", "Completed", "ลูกค้าประจำ"),
    (4, 5, 2, "2026-11-21", "14:00", "Booking", "Completed", None),
    (6, 6, 7, "2026-11-21", "15:00", "Walk-in", "Completed", None),
    (7, 2, 9, "2026-11-22", "10:30", "Booking", "Completed", "สีชมพูพาสเทล"),
    (8, 7, 4, "2026-11-22", "12:00", "Booking", "Cancelled", "ลูกค้ายกเลิกล่วงหน้า"),
    (9, 3, 10, "2026-11-22", "13:30", "Booking", "Completed", None),
    (10, 4, 3, "2026-11-22", "16:00", "Walk-in", "Completed", None),
    (11, 8, 11, "2026-11-23", "10:00", "Booking", "Completed", None),
    (12, 9, 1, "2026-11-23", "11:00", "Walk-in", "Completed", None),
    (1, 2, 8, "2026-11-23", "14:00", "Booking", "No-show", None),
    (5, 1, 9, "2026-11-24", "10:00", "Booking", "Completed", None),
    (2, 5, 12, "2026-11-24", "11:30", "Walk-in", "Completed", None),
    (3, 6, 3, "2026-11-24", "13:00", "Booking", "Completed", None),
    (7, 7, 5, "2026-11-24", "15:00", "Booking", "Completed", None),
    (4, 3, 4, "2026-11-25", "10:00", "Booking", "Completed", None),
    (6, 2, 10, "2026-11-25", "11:00", "Walk-in", "Completed", None),
    (8, 4, 7, "2026-11-25", "13:00", "Booking", "Booked", None),
    (9, 8, 2, "2026-11-25", "14:30", "Booking", "Booked", None),
    (10, 1, 6, "2026-11-26", "10:00", "Booking", "Booked", "ขอทรงสี่เหลี่ยม"),
    (11, 3, 3, "2026-11-26", "13:00", "Booking", "Booked", None),
    (12, 5, 11, "2026-11-27", "11:00", "Booking", "Booked", None),
    (1, 7, 9, "2026-11-27", "15:00", "Booking", "Booked", None),
    (5, 2, 5, "2026-11-28", "10:00", "Booking", "Booked", None),
    (2, 6, 4, "2026-11-28", "13:00", "Booking", "Booked", None),
    (7, 9, 8, "2026-11-29", "14:00", "Booking", "Booked", None),
    (3, 4, 10, "2026-11-30", "11:00", "Booking", "Booked", None),
    (6, 1, 3, "2026-12-01", "10:00", "Booking", "Booked", None),
]

# appointment_id, discount, method, paid_at   (amount = ราคาบริการ - ส่วนลด)
payments = [
    (1, 0, "PromptPay", "2026-11-20 11:05"),
    (2, 50, "Credit Card", "2026-11-20 12:35"),
    (3, 0, "Cash", "2026-11-20 13:50"),
    (4, 100, "PromptPay", "2026-11-21 12:05"),
    (5, 0, "Cash", "2026-11-21 15:05"),
    (6, 0, "PromptPay", "2026-11-21 15:35"),
    (7, 0, "PromptPay", "2026-11-22 11:20"),
    (9, 0, "Cash", "2026-11-22 14:05"),
    (10, 0, "PromptPay", "2026-11-22 17:05"),
    (11, 0, "Credit Card", "2026-11-23 10:50"),
    (12, 0, "Cash", "2026-11-23 11:50"),
    (14, 35, "PromptPay", "2026-11-24 10:50"),
    (15, 0, "Cash", "2026-11-24 12:05"),
    (16, 0, "PromptPay", "2026-11-24 14:05"),
    (17, 80, "Credit Card", "2026-11-24 16:35"),
    (18, 0, "PromptPay", "2026-11-25 11:05"),
    (19, 0, "Cash", "2026-11-25 11:35"),
]


def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        conn.executescript(f.read())

    conn.executemany(
        "INSERT INTO Customers (full_name, phone, email, birth_date, note) VALUES (?,?,?,?,?)",
        customers)
    conn.executemany(
        "INSERT INTO Staff (full_name, nickname, phone, position, commission_rate, hire_date, is_active)"
        " VALUES (?,?,?,?,?,?,?)", staff)
    conn.executemany(
        "INSERT INTO Services (service_name, category, duration_min, price, description) VALUES (?,?,?,?,?)",
        services)
    conn.executemany(
        "INSERT INTO Appointments (customer_id, staff_id, service_id, appointment_date, start_time,"
        " booking_type, status, note) VALUES (?,?,?,?,?,?,?,?)", appointments)

    for appt_id, discount, method, paid_at in payments:
        price = conn.execute(
            "SELECT s.price FROM Appointments a JOIN Services s ON a.service_id = s.service_id"
            " WHERE a.appointment_id = ?", (appt_id,)).fetchone()[0]
        conn.execute(
            "INSERT INTO Payments (appointment_id, amount, discount, method, paid_at) VALUES (?,?,?,?,?)",
            (appt_id, price - discount, discount, method, paid_at))

    conn.commit()
    for t in ["Customers", "Staff", "Services", "Appointments", "Payments"]:
        n = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"{t:<13} {n:>3} records")
    conn.close()
    print("สร้าง database.db เรียบร้อย")


if __name__ == "__main__":
    init_db()
