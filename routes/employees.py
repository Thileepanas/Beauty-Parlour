from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from decorators import role_required
from models import db, Employee, User

employees_bp = Blueprint('employees', __name__, url_prefix='/employees')


def _next_emp_code():
    last = Employee.query.order_by(Employee.id.desc()).first()
    n = (last.id + 1) if last else 1
    return f'EMP{n:03d}'


@employees_bp.route('/')
@login_required
@role_required('admin', 'manager')
def list_employees():
    employees = Employee.query.order_by(Employee.emp_code).all()
    return render_template('employees.html', employees=employees)


@employees_bp.route('/add', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def add_employee():
    if request.method == 'POST':
        try:
            emp = Employee(
                emp_code=request.form.get('emp_code') or _next_emp_code(),
                name=request.form['name'],
                phone=request.form.get('phone'),
                specialization=request.form.get('specialization'),
                commission_pct=float(request.form.get('commission_pct') or 0),
                base_salary=float(request.form.get('base_salary') or 0),
                join_date=date.today(),
                active=True,
            )
            db.session.add(emp)
            db.session.flush()

            # optional login
            uname = request.form.get('username')
            pwd = request.form.get('password')
            if uname and pwd:
                db.session.add(User(
                    username=uname, password_hash='',
                    role='employee', employee_id=emp.id
                ))
                u = User.query.filter_by(username=uname).first()
                u.set_password(pwd)
            db.session.commit()
            flash('Employee added', 'success')
            return redirect(url_for('employees.list_employees'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {e}', 'danger')
    return render_template('employee_form.html', emp=None,
                           next_code=_next_emp_code())


@employees_bp.route('/<int:eid>/edit', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def edit_employee(eid):
    emp = Employee.query.get_or_404(eid)
    if request.method == 'POST':
        emp.name = request.form['name']
        emp.phone = request.form.get('phone')
        emp.specialization = request.form.get('specialization')
        emp.commission_pct = float(request.form.get('commission_pct') or 0)
        emp.base_salary = float(request.form.get('base_salary') or 0)
        emp.active = bool(request.form.get('active'))
        db.session.commit()
        flash('Employee updated', 'success')
        return redirect(url_for('employees.list_employees'))
    return render_template('employee_form.html', emp=emp, next_code=None)


@employees_bp.route('/<int:eid>/toggle', methods=['POST'])
@login_required
@role_required('admin')
def toggle_employee(eid):
    emp = Employee.query.get_or_404(eid)
    emp.active = not emp.active
    db.session.commit()
    return redirect(url_for('employees.list_employees'))