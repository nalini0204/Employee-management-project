from flask import Flask, render_template, redirect, url_for, request, flash, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from datetime import datetime, date
from models import db, User, Employee, Department, Attendance, SalaryPayment
import sqlalchemy as sa
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'staffsphere-secret-security-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///staffsphere.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# Dashboard Route
@app.route('/')
@app.route('/dashboard')
@login_required
def dashboard():
    total_employees = Employee.query.count()
    total_departments = Department.query.count()
    
    # Total active monthly payroll budget (sum of base salaries of active employees)
    monthly_payroll = db.session.query(sa.func.sum(Employee.base_salary)).filter(Employee.status == 'Active').scalar() or 0.0
    
    # Calculate Today's Attendance Rate
    today = date.today()
    total_active_staff = Employee.query.filter_by(status='Active').count()
    
    today_present = Attendance.query.filter(
        Attendance.date == today, 
        Attendance.status.in_(['Present', 'Late'])
    ).count()
    
    attendance_rate = 0
    if total_active_staff > 0:
        attendance_rate = round((today_present / total_active_staff) * 100)
    
    # Prepare charts data
    departments = Department.query.all()
    chart_labels = []
    chart_dept_counts = []
    chart_payroll_amounts = []
    
    for dept in departments:
        chart_labels.append(dept.name)
        # Count employees in this dept
        dept_staff_count = Employee.query.filter_by(department_id=dept.id).count()
        chart_dept_counts.append(dept_staff_count)
        
        # Calculate salary budget for this dept
        dept_payroll = db.session.query(sa.func.sum(Employee.base_salary)).filter(
            Employee.department_id == dept.id, Employee.status == 'Active'
        ).scalar() or 0.0
        chart_payroll_amounts.append(dept_payroll)
        
    recent_employees = Employee.query.order_by(Employee.hire_date.desc()).limit(5).all()
    
    # Get recent attendance logs for today
    recent_attendance = Attendance.query.filter_by(date=today).limit(5).all()

    return render_template(
        'dashboard.html',
        active_page='dashboard',
        total_employees=total_employees,
        total_departments=total_departments,
        monthly_payroll=monthly_payroll,
        attendance_rate=attendance_rate,
        chart_labels=chart_labels,
        chart_dept_counts=chart_dept_counts,
        chart_payroll_amounts=chart_payroll_amounts,
        recent_employees=recent_employees,
        recent_attendance=recent_attendance
    )

# Authentication Routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            flash('Success: Welcome back!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid admin credentials. Please try again.', 'error')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    logout_user()
    flash('Successfully logged out.', 'info')
    return redirect(url_for('login'))

# Employee Directory CRUD Actions
@app.route('/employees')
@login_required
def employees():
    all_employees = Employee.query.all()
    departments = Department.query.all()
    return render_template(
        'employees.html',
        active_page='employees',
        employees=all_employees,
        departments=departments
    )

@app.route('/employees/add', methods=['POST'])
@login_required
def add_employee():
    # Auto-generate employee code
    last_emp = Employee.query.order_by(Employee.id.desc()).first()
    next_num = 101
    if last_emp:
        try:
            # Extract number from EMPxyz
            last_num = int(last_emp.emp_code.replace('EMP', ''))
            next_num = last_num + 1
        except ValueError:
            next_num = last_emp.id + 101
            
    emp_code = f"EMP{next_num}"
    
    first_name = request.form.get('first_name')
    last_name = request.form.get('last_name')
    email = request.form.get('email')
    phone = request.form.get('phone')
    job_title = request.form.get('job_title')
    department_id = request.form.get('department_id')
    status = request.form.get('status', 'Active')
    base_salary = float(request.form.get('base_salary') or 0.0)
    
    # Convert hire date string
    hire_date_str = request.form.get('hire_date')
    hire_date = datetime.strptime(hire_date_str, '%Y-%m-%d').date() if hire_date_str else date.today()
    
    # Check if email already exists
    existing = Employee.query.filter_by(email=email).first()
    if existing:
        flash(f'Error: Employee with email {email} already exists.', 'error')
        return redirect(url_for('employees'))

    new_emp = Employee(
        emp_code=emp_code,
        first_name=first_name,
        last_name=last_name,
        email=email,
        phone=phone,
        job_title=job_title,
        department_id=department_id,
        status=status,
        base_salary=base_salary,
        hire_date=hire_date
    )
    
    db.session.add(new_emp)
    db.session.commit()
    
    flash(f"Successfully added employee: {new_emp.full_name} ({new_emp.emp_code})", "success")
    return redirect(url_for('employees'))

@app.route('/employees/edit/<int:id>', methods=['POST'])
@login_required
def edit_employee(id):
    emp = Employee.query.get_or_404(id) if hasattr(Employee.query, 'get_or_404') else db.session.get(Employee, id)
    if not emp:
        flash("Error: Employee not found.", "error")
        return redirect(url_for('employees'))

    emp.first_name = request.form.get('first_name')
    emp.last_name = request.form.get('last_name')
    emp.email = request.form.get('email')
    emp.phone = request.form.get('phone')
    emp.job_title = request.form.get('job_title')
    emp.department_id = request.form.get('department_id')
    emp.status = request.form.get('status')
    emp.base_salary = float(request.form.get('base_salary') or 0.0)
    
    hire_date_str = request.form.get('hire_date')
    if hire_date_str:
        emp.hire_date = datetime.strptime(hire_date_str, '%Y-%m-%d').date()

    db.session.commit()
    flash(f"Updated profile details for {emp.full_name}.", "success")
    return redirect(url_for('employees'))

@app.route('/employees/delete/<int:id>')
@login_required
def delete_employee(id):
    emp = db.session.get(Employee, id)
    if emp:
        name = emp.full_name
        db.session.delete(emp)
        db.session.commit()
        flash(f"Successfully deleted {name} and associated history records.", "success")
    else:
        flash("Error: Employee records not found.", "error")
    return redirect(url_for('employees'))

# Department Management Actions
@app.route('/departments')
@login_required
def departments():
    all_depts = Department.query.all()
    return render_template(
        'departments.html',
        active_page='departments',
        departments=all_depts
    )

@app.route('/departments/add', methods=['POST'])
@login_required
def add_department():
    name = request.form.get('name')
    manager_name = request.form.get('manager_name')
    description = request.form.get('description')
    
    existing = Department.query.filter_by(name=name).first()
    if existing:
        flash(f"Error: Department '{name}' already exists.", "error")
        return redirect(url_for('departments'))
        
    new_dept = Department(
        name=name,
        manager_name=manager_name,
        description=description
    )
    db.session.add(new_dept)
    db.session.commit()
    flash(f"Created department: {new_dept.name}", "success")
    return redirect(url_for('departments'))

@app.route('/departments/edit/<int:id>', methods=['POST'])
@login_required
def edit_department(id):
    dept = db.session.get(Department, id)
    if not dept:
        flash("Error: Department not found.", "error")
        return redirect(url_for('departments'))
        
    dept.name = request.form.get('name')
    dept.manager_name = request.form.get('manager_name')
    dept.description = request.form.get('description')
    
    db.session.commit()
    flash(f"Updated department details for {dept.name}.", "success")
    return redirect(url_for('departments'))

@app.route('/departments/delete/<int:id>')
@login_required
def delete_department(id):
    dept = db.session.get(Department, id)
    if dept:
        name = dept.name
        # Set employees' department to a placeholder or reject deletion if staff is present
        # To avoid database constraint crashes, we will reject deletion if there are active staff.
        if len(dept.employees) > 0:
            flash(f"Error: Cannot delete {name}. Please reassign the {len(dept.employees)} employees in this department first.", "error")
        else:
            db.session.delete(dept)
            db.session.commit()
            flash(f"Successfully deleted department '{name}'", "success")
    return redirect(url_for('departments'))

# Attendance Management Actions
@app.route('/attendance')
@login_required
def attendance():
    # Filter by selected date (defaulting to today)
    date_str = request.args.get('date')
    if date_str:
        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            date_obj = date.today()
    else:
        date_obj = date.today()
        
    selected_date_str = date_obj.strftime('%Y-%m-%d')
    active_employees = Employee.query.filter_by(status='Active').all()
    
    # Sync: Make sure an attendance log row exists for every active employee on that specific date!
    attendance_list = []
    for emp in active_employees:
        att = Attendance.query.filter_by(employee_id=emp.id, date=date_obj).first()
        if not att:
            # Create a default "Present" log record
            att = Attendance(
                employee_id=emp.id,
                date=date_obj,
                status='Present',
                check_in_time='09:00',
                check_out_time='18:00'
            )
            db.session.add(att)
            db.session.commit()
            
        # Format dictionary payload with quick model accessors for JSON payload stringification
        data = att.to_dict()
        data['employee'] = emp
        attendance_list.append(data)
        
    return render_template(
        'attendance.html',
        active_page='attendance',
        attendance_list=attendance_list,
        selected_date=selected_date_str,
        date_obj=date_obj
    )

@app.route('/attendance/log/<int:emp_id>', methods=['POST'])
@login_required
def log_attendance(emp_id):
    date_str = request.form.get('date')
    status = request.form.get('status')
    check_in = request.form.get('check_in_time')
    check_out = request.form.get('check_out_time')
    
    date_obj = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else date.today()
    
    att = Attendance.query.filter_by(employee_id=emp_id, date=date_obj).first()
    if not att:
        att = Attendance(employee_id=emp_id, date=date_obj)
        db.session.add(att)
        
    att.status = status
    att.check_in_time = check_in if status in ['Present', 'Late'] else None
    att.check_out_time = check_out if status in ['Present', 'Late'] else None
    db.session.commit()
    
    # Get employee details
    emp = db.session.get(Employee, emp_id)
    name = emp.full_name if emp else "Employee"
    
    flash(f"Update: Attendance logged for {name} on {date_obj.strftime('%b %d, %Y')}.", "success")
    return redirect(url_for('attendance', date=date_str))

# Payroll Actions
@app.route('/payroll')
@login_required
def payroll():
    salary_payments = SalaryPayment.query.order_by(SalaryPayment.pay_date.desc()).all()
    employees = Employee.query.filter_by(status='Active').all()
    
    # Summarized payroll metrics
    staff_paid_count = db.session.query(sa.func.count(sa.distinct(SalaryPayment.employee_id))).scalar() or 0
    total_disbursed = db.session.query(sa.func.sum(SalaryPayment.amount)).scalar() or 0.0
    
    # Attach data for rendering table properly
    disbursements = []
    for log in salary_payments:
        d = log.to_dict()
        disbursements.append(d)

    return render_template(
        'payroll.html',
        active_page='payroll',
        salary_payments=disbursements,
        employees=employees,
        staff_paid_count=staff_paid_count,
        total_disbursed=total_disbursed
    )

@app.route('/payroll/pay/<int:emp_id>', methods=['POST'])
@login_required
def pay_salary(emp_id):
    amount = float(request.form.get('amount') or 0.0)
    pay_period = request.form.get('pay_period')
    notes = request.form.get('notes')
    
    emp = db.session.get(Employee, emp_id)
    if not emp:
        flash("Error: Employee not found.", "error")
        return redirect(url_for('payroll'))
        
    # Check if already paid for the period
    duplicate = SalaryPayment.query.filter_by(employee_id=emp_id, pay_period=pay_period).first()
    if duplicate:
        flash(f"Warning: Employee {emp.full_name} has already been paid for the period '{pay_period}'. Check history ledger below.", "error")
        return redirect(url_for('payroll'))
        
    payment = SalaryPayment(
        employee_id=emp_id,
        amount=amount,
        pay_period=pay_period,
        notes=notes,
        pay_date=date.today()
    )
    
    db.session.add(payment)
    db.session.commit()
    
    flash(f"Disbursement Logged: Pay slip successfully recorded for {emp.full_name}.", "success")
    return redirect(url_for('payroll'))

@app.route('/payroll/delete/<int:id>')
@login_required
def delete_payment(id):
    pmt = db.session.get(SalaryPayment, id)
    if pmt:
        db.session.delete(pmt)
        db.session.commit()
        flash("Rollback: Payout transaction removed from salary history ledger.", "success")
    else:
        flash("Error: Payment record not found.", "error")
    return redirect(url_for('payroll'))

if __name__ == '__main__':
    app.run(debug=True)
