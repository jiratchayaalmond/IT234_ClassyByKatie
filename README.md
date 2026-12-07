# Classy by Katie – ระบบจองคิวร้านทำเล็บ
IT234 Introduction to Database · Mini-Project: My First Data App (Flask + SQLite)

## โครงสร้างโฟลเดอร์
```
IT234_ClassyByKatie/
├── app.py            # Flask web server (routes + SQL)
├── database.db       # ฐานข้อมูล SQLite (5 ตาราง + mock data)
├── schema.sql        # คำสั่ง CREATE TABLE
├── init_db.py        # สร้าง database.db ใหม่ + ใส่ mock data
├── database.dbml     # โค้ดสำหรับวาด ER Diagram ใน dbdiagram.io
├── requirements.txt
└── templates/        # หน้าเว็บ HTML (Jinja2)
```

## วิธีรันบนเครื่อง
```bash
pip install -r requirements.txt
python init_db.py     # (ไม่บังคับ) รีเซ็ตข้อมูลกลับเป็นค่าเริ่มต้น
python app.py         # เปิด http://127.0.0.1:5000
```

## ขึ้น GitHub (repo ต้องชื่อ IT234_ชื่อกลุ่ม)
1. github.com → New repository → ชื่อ `IT234_ClassyByKatie` → Public → Create
2. ในโฟลเดอร์โปรเจกต์:
```bash
git init
git add .
git commit -m "IT234 mini project: Classy by Katie"
git branch -M main
git remote add origin https://github.com/<username>/IT234_ClassyByKatie.git
git push -u origin main
```
(หรือใช้ปุ่ม "uploading an existing file" บนหน้า repo แล้วลากไฟล์ทั้งหมดขึ้นไป)

## Deploy บน PythonAnywhere
1. สมัคร/ล็อกอิน https://www.pythonanywhere.com (บัญชี Beginner ฟรี)
2. แท็บ **Consoles → Bash** แล้วพิมพ์
   `git clone https://github.com/<username>/IT234_ClassyByKatie.git`
3. แท็บ **Web → Add a new web app → Next → Flask → Python 3.10 (หรือใหม่กว่า)**
   ช่อง path ให้ใส่ `/home/<pa_username>/IT234_ClassyByKatie/app.py`
4. เปิดไฟล์ **WSGI configuration** (ลิงก์ในหน้า Web) แก้ให้เป็น
```python
import sys
path = '/home/<pa_username>/IT234_ClassyByKatie'
if path not in sys.path:
    sys.path.append(path)
from app import app as application
```
5. กด **Reload** สีเขียว → เปิด `https://<pa_username>.pythonanywhere.com`
   (app.py ใช้ path เต็มของ database.db อยู่แล้ว จึงหาไฟล์ฐานข้อมูลเจอแน่นอน)
