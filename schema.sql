-- =========================================================
--  Classy by Katie : Nail Salon Booking System
--  IT234 Introduction to Database - Mini Project
--  SQLite schema (5 related tables)
-- =========================================================
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS Payments;
DROP TABLE IF EXISTS Appointments;
DROP TABLE IF EXISTS Services;
DROP TABLE IF EXISTS Staff;
DROP TABLE IF EXISTS Customers;

-- 1) Customers : ลูกค้าของร้าน
CREATE TABLE Customers (
    customer_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name     TEXT    NOT NULL,
    phone         TEXT    NOT NULL UNIQUE,          -- ใช้ค้นหาลูกค้า ห้ามซ้ำ
    email         TEXT    UNIQUE,                   -- ไม่บังคับ (ลูกค้าบางคนไม่มีอีเมล)
    birth_date    DATE,                             -- ไม่บังคับ ใช้ทำโปรวันเกิด
    note          TEXT,                             -- เช่น แพ้น้ำยา / ชอบสีโทนนู้ด
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 2) Staff : ช่างทำเล็บ / ผู้จัดการ
CREATE TABLE Staff (
    staff_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name       TEXT    NOT NULL,
    nickname        TEXT,
    phone           TEXT    NOT NULL UNIQUE,
    position        TEXT    NOT NULL
                    CHECK (position IN ('Nail Technician', 'Senior Technician', 'Manager')),
    commission_rate REAL    NOT NULL DEFAULT 0.10
                    CHECK (commission_rate BETWEEN 0 AND 1),
    hire_date       DATE    NOT NULL,
    is_active       INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

-- 3) Services : รายการบริการและราคา
CREATE TABLE Services (
    service_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    service_name  TEXT    NOT NULL UNIQUE,          -- ห้ามมีชื่อบริการซ้ำ
    category      TEXT    NOT NULL
                  CHECK (category IN ('Manicure', 'Pedicure', 'Gel', 'Extension', 'Nail Art', 'Spa')),
    duration_min  INTEGER NOT NULL CHECK (duration_min > 0),
    price         REAL    NOT NULL CHECK (price >= 0),
    description   TEXT
);

-- 4) Appointments : การจองคิว / Walk-in (ตารางหลักของระบบ)
CREATE TABLE Appointments (
    appointment_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id      INTEGER NOT NULL,
    staff_id         INTEGER NOT NULL,
    service_id       INTEGER NOT NULL,
    appointment_date DATE    NOT NULL,
    start_time       TEXT    NOT NULL,              -- รูปแบบ HH:MM
    booking_type     TEXT    NOT NULL DEFAULT 'Booking'
                     CHECK (booking_type IN ('Booking', 'Walk-in')),
    status           TEXT    NOT NULL DEFAULT 'Booked'
                     CHECK (status IN ('Booked', 'Completed', 'Cancelled', 'No-show')),
    note             TEXT,
    FOREIGN KEY (customer_id) REFERENCES Customers(customer_id) ON DELETE RESTRICT,
    FOREIGN KEY (staff_id)    REFERENCES Staff(staff_id)        ON DELETE RESTRICT,
    FOREIGN KEY (service_id)  REFERENCES Services(service_id)   ON DELETE RESTRICT,
    UNIQUE (staff_id, appointment_date, start_time)  -- ช่าง 1 คนรับได้ 1 คิวต่อช่วงเวลา
);

-- 5) Payments : การชำระเงิน (1 นัดหมาย ชำระได้ 1 ครั้ง)
CREATE TABLE Payments (
    payment_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    appointment_id  INTEGER NOT NULL UNIQUE,
    amount          REAL    NOT NULL CHECK (amount >= 0),
    discount        REAL    NOT NULL DEFAULT 0 CHECK (discount >= 0),
    method          TEXT    NOT NULL
                    CHECK (method IN ('Cash', 'PromptPay', 'Credit Card')),
    paid_at         DATETIME NOT NULL,
    FOREIGN KEY (appointment_id) REFERENCES Appointments(appointment_id) ON DELETE CASCADE
);
