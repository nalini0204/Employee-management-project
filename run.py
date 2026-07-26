from app import app, db
from models import User, Department, Employee, Attendance, SalaryPayment
from datetime import datetime, date, timedelta
import os

def seed_database():
    print("Checking database state...")
    # Check if admin user exists, if so we assume database is seeded
    admin = User.query.filter_by(username='admin').first()
    if admin:
        print("Database already seeded.")
        return

    print("Seeding database with default datasets...")
    
    # 1. Create Admin User
    admin_user = User(username='admin')
    admin_user.set_password('admin123')
    db.session.add(admin_user)
    
    # 2. Create Departments
    depts = [
        Department(name='Engineering', manager_name='Sarah Jenkins', description='Core product engineering and infrastructure.'),
        Department(name='Marketing', manager_name='Marcus Vance', description='Brand growth, digital campaigns, and social media outreach.'),
        Department(name='Human Resources', manager_name='Emily Watson', description='Talent acquisition, employee care, payroll coordination.'),
        Department(name='Sales & Accounts', manager_name='David Miller', description='Enterprise revenue generation and client partnership execution.')
    ]
    for d in depts:
        db.session.add(d)
    
    # Flush to get IDs
    db.session.commit()
    
    # 3. Create Employees
    employees = [
        Employee(emp_code='EMP101', first_name='Alice', last_name='Vance', email='alice.v@staffsphere.com', phone='+1 (555) 019-2234', job_title='Lead Software Architect', department_id=depts[0].id, status='Active', base_salary=8500.00, hire_date=date.today() - timedelta(days=730)),
        Employee(emp_code='EMP102', first_name='Bob', last_name='Jenkins', email='bob.j@staffsphere.com', phone='+1 (555) 014-9912', job_title='Frontend Engineer', department_id=depts[0].id, status='Active', base_salary=5800.00, hire_date=date.today() - timedelta(days=365)),
        Employee(emp_code='EMP103', first_name='Charlie', last_name='Rose', email='charlie.r@staffsphere.com', phone='+1 (555) 018-8811', job_title='Senior Designer', department_id=depts[1].id, status='Active', base_salary=4800.00, hire_date=date.today() - timedelta(days=120)),
        Employee(emp_code='EMP104', first_name='Diana', last_name='Prince', email='diana.p@staffsphere.com', phone='+1 (555) 017-7722', job_title='HR Generalist', department_id=depts[2].id, status='Active', base_salary=4200.00, hire_date=date.today() - timedelta(days=450)),
        Employee(emp_code='EMP105', first_name='Ethan', last_name='Hunt', email='ethan.h@staffsphere.com', phone='+1 (555) 012-3344', job_title='Account Manager', department_id=depts[3].id, status='Active', base_salary=5200.00, hire_date=date.today() - timedelta(days=90)),
        Employee(emp_code='EMP106', first_name='Frank', last_name='Castle', email='frank.c@staffsphere.com', phone='+1 (555) 015-4422', job_title='Junior developer', department_id=depts[0].id, status='Inactive', base_salary=3500.00, hire_date=date.today() - timedelta(days=200))
    ]
    for e in employees:
        db.session.add(e)
        
    db.session.commit()
    
    # 4. Create historic and current Attendance
    today = date.today()
    yesterday = today - timedelta(days=1)
    
    # Log today's attendance
    attendance_today = [
        Attendance(employee_id=employees[0].id, date=today, status='Present', check_in_time='08:45', check_out_time='17:30'),
        Attendance(employee_id=employees[1].id, date=today, status='Late', check_in_time='09:45', check_out_time='18:15'),
        Attendance(employee_id=employees[2].id, date=today, status='Present', check_in_time='09:00', check_out_time='17:45'),
        Attendance(employee_id=employees[3].id, date=today, status='Leave', check_in_time=None, check_out_time=None),
        Attendance(employee_id=employees[4].id, date=today, status='Present', check_in_time='08:50', check_out_time='17:05'),
    ]
    
    # Log yesterday's attendance
    attendance_yesterday = [
        Attendance(employee_id=employees[0].id, date=yesterday, status='Present', check_in_time='08:55', check_out_time='17:40'),
        Attendance(employee_id=employees[1].id, date=yesterday, status='Present', check_in_time='08:50', check_out_time='17:45'),
        Attendance(employee_id=employees[2].id, date=yesterday, status='Absent', check_in_time=None, check_out_time=None),
        Attendance(employee_id=employees[3].id, date=yesterday, status='Present', check_in_time='09:00', check_out_time='17:00'),
        Attendance(employee_id=employees[4].id, date=yesterday, status='Present', check_in_time='08:52', check_out_time='17:15'),
    ]
    
    for att in attendance_today + attendance_yesterday:
        db.session.add(att)
        
    # 5. Create some Salary payments for last month
    last_month_name = (date.today().replace(day=1) - timedelta(days=1)).strftime("%B %Y")
    payments = [
        SalaryPayment(employee_id=employees[0].id, amount=employees[0].base_salary, pay_period=last_month_name, pay_date=date.today() - timedelta(days=15), status='Paid', notes='Standard wages.'),
        SalaryPayment(employee_id=employees[1].id, amount=employees[1].base_salary, pay_period=last_month_name, pay_date=date.today() - timedelta(days=15), status='Paid', notes='Standard wages.'),
        SalaryPayment(employee_id=employees[2].id, amount=employees[2].base_salary, pay_period=last_month_name, pay_date=date.today() - timedelta(days=15), status='Paid', notes='Standard wages.'),
        SalaryPayment(employee_id=employees[3].id, amount=employees[3].base_salary, pay_period=last_month_name, pay_date=date.today() - timedelta(days=15), status='Paid', notes='Standard wages.'),
        SalaryPayment(employee_id=employees[4].id, amount=employees[4].base_salary, pay_period=last_month_name, pay_date=date.today() - timedelta(days=15), status='Paid', notes='Standard wages.')
    ]
    for p in payments:
        db.session.add(p)
        
    db.session.commit()
    print("Database seeding completed.")

if __name__ == '__main__':
    with app.app_context():
        # Create tables
        db.create_all()
        # Seed
        seed_database()
        
    print("\n-------------------------------------------")
    print("StaffSphere Server starting on http://127.0.0.1:5000")
    print("Default Credentials: admin / admin123")
    print("-------------------------------------------\n")
    
    # Run server on port 5000
    app.run(host='127.0.0.1', port=5000, debug=False)
