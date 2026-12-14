from datetime import datetime, date
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

ROLES = ('admin', 'manager', 'receptionist', 'employee')


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120))
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='employee')
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'))
    otp_enabled = db.Column(db.Boolean, default=False)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    employee = db.relationship('Employee', foreign_keys=[employee_id])

    def set_password(self, pw):
        self.password_hash = generate_password_hash(pw)

    def check_password(self, pw):
        return check_password_hash(self.password_hash, pw)

    @property
    def is_active(self):
        return self.active


class Employee(db.Model):
    __tablename__ = 'employees'
    id = db.Column(db.Integer, primary_key=True)
    emp_code = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    specialization = db.Column(db.String(200))
    commission_pct = db.Column(db.Float, default=0.0)
    base_salary = db.Column(db.Float, default=0.0)
    join_date = db.Column(db.Date, default=date.today)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Chair(db.Model):
    __tablename__ = 'chairs'
    id = db.Column(db.Integer, primary_key=True)
    chair_no = db.Column(db.Integer, nullable=False)
    label = db.Column(db.String(50))
    status = db.Column(db.String(20), default='free')  # free/occupied/cleaning
    active = db.Column(db.Boolean, default=True)


class Service(db.Model):
    __tablename__ = 'services'
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(50))
    name = db.Column(db.String(100), nullable=False)
    rate = db.Column(db.Float, nullable=False)
    duration_min = db.Column(db.Integer, default=30)
    active = db.Column(db.Boolean, default=True)


class Customer(db.Model):
    __tablename__ = 'customers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Visit(db.Model):
    __tablename__ = 'visits'
    id = db.Column(db.Integer, primary_key=True)
    chair_id = db.Column(db.Integer, db.ForeignKey('chairs.id'))
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'))
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'))
    customer_name = db.Column(db.String(100))
    in_time = db.Column(db.DateTime, default=datetime.utcnow)
    out_time = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='in_progress')
    subtotal = db.Column(db.Float, default=0.0)
    discount = db.Column(db.Float, default=0.0)
    total = db.Column(db.Float, default=0.0)
    payment_mode = db.Column(db.String(20))
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    notes = db.Column(db.Text)

    chair = db.relationship('Chair')
    employee = db.relationship('Employee')
    customer = db.relationship('Customer')
    items = db.relationship('VisitItem', backref='visit', cascade='all, delete-orphan')


class VisitItem(db.Model):
    __tablename__ = 'visit_items'
    id = db.Column(db.Integer, primary_key=True)
    visit_id = db.Column(db.Integer, db.ForeignKey('visits.id'))
    service_id = db.Column(db.Integer, db.ForeignKey('services.id'))
    service_name_snap = db.Column(db.String(100))
    rate_snap = db.Column(db.Float)
    qty = db.Column(db.Integer, default=1)

    service = db.relationship('Service')


class OTPCode(db.Model):
    __tablename__ = 'otp_codes'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    code = db.Column(db.String(10))
    expires_at = db.Column(db.DateTime)
    used = db.Column(db.Boolean, default=False)


class Attendance(db.Model):
    __tablename__ = 'attendance'
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    check_in = db.Column(db.DateTime)
    check_out = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='present')  # present/absent/half_day/leave
    notes = db.Column(db.String(200))

    employee = db.relationship('Employee')
    __table_args__ = (db.UniqueConstraint('employee_id', 'date', name='uq_emp_date'),)


class SalarySlip(db.Model):
    __tablename__ = 'salary_slips'
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    month = db.Column(db.Integer, nullable=False)
    year = db.Column(db.Integer, nullable=False)
    base_salary = db.Column(db.Float, default=0.0)
    commission = db.Column(db.Float, default=0.0)
    absent_deduction = db.Column(db.Float, default=0.0)
    other_deduction = db.Column(db.Float, default=0.0)
    net_salary = db.Column(db.Float, default=0.0)
    paid_status = db.Column(db.String(20), default='pending')
    paid_at = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)

    employee = db.relationship('Employee')
    __table_args__ = (db.UniqueConstraint('employee_id', 'month', 'year', name='uq_emp_salary'),)