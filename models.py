from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Department(db.Model):
    __tablename__ = 'departments'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    manager_name = db.Column(db.String(100))
    description = db.Column(db.Text)
    employees = db.relationship('Employee', backref='department', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'manager_name': self.manager_name,
            'description': self.description,
            'employee_count': len(self.employees)
        }

class Employee(db.Model):
    __tablename__ = 'employees'
    id = db.Column(db.Integer, primary_key=True)
    emp_code = db.Column(db.String(20), unique=True, nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    hire_date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    job_title = db.Column(db.String(100), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=False)
    status = db.Column(db.String(20), default='Active')  # Active, Inactive, Suspended
    base_salary = db.Column(db.Float, nullable=False, default=0.0)
    
    attendances = db.relationship('Attendance', backref='employee', cascade='all, delete-orphan', lazy=True)
    salaries = db.relationship('SalaryPayment', backref='employee', cascade='all, delete-orphan', lazy=True)

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def to_dict(self):
        return {
            'id': self.id,
            'emp_code': self.emp_code,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': self.full_name,
            'email': self.email,
            'phone': self.phone,
            'hire_date': self.hire_date.strftime('%Y-%m-%d'),
            'job_title': self.job_title,
            'department_id': self.department_id,
            'department_name': self.department.name if self.department else 'N/A',
            'status': self.status,
            'base_salary': self.base_salary
        }

class Attendance(db.Model):
    __tablename__ = 'attendance'
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    status = db.Column(db.String(20), nullable=False, default='Present')  # Present, Absent, Late, Leave
    check_in_time = db.Column(db.String(10))  # HH:MM
    check_out_time = db.Column(db.String(10)) # HH:MM

    def to_dict(self):
        return {
            'id': self.id,
            'employee_id': self.employee_id,
            'employee_name': self.employee.full_name,
            'emp_code': self.employee.emp_code,
            'date': self.date.strftime('%Y-%m-%d'),
            'status': self.status,
            'check_in_time': self.check_in_time or '-',
            'check_out_time': self.check_out_time or '-'
        }

class SalaryPayment(db.Model):
    __tablename__ = 'salary_payments'
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    pay_period = db.Column(db.String(50), nullable=False) # e.g. "July 2026"
    pay_date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    status = db.Column(db.String(20), default='Paid')  # Paid, Pending
    notes = db.Column(db.String(200))

    def to_dict(self):
        return {
            'id': self.id,
            'employee_id': self.employee_id,
            'employee_name': self.employee.full_name,
            'emp_code': self.employee.emp_code,
            'amount': self.amount,
            'pay_period': self.pay_period,
            'pay_date': self.pay_date.strftime('%Y-%m-%d'),
            'status': self.status,
            'notes': self.notes or ''
        }
