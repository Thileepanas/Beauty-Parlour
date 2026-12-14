from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from decorators import role_required
from models import db, User, Employee, ROLES

users_bp = Blueprint('users', __name__, url_prefix='/users')


@users_bp.route('/')
@login_required
@role_required('admin')
def list_users():
    users = User.query.order_by(User.id).all()
    employees = Employee.query.filter_by(active=True).all()
    return render_template('users.html', users=users, employees=employees, roles=ROLES)


@users_bp.route('/add', methods=['POST'])
@login_required
@role_required('admin')
def add_user():
    uname = request.form['username'].strip()
    pwd = request.form['password']
    role = request.form['role']
    email = request.form.get('email', '').strip()
    otp = bool(request.form.get('otp_enabled'))
    emp_id = request.form.get('employee_id')
    if User.query.filter_by(username=uname).first():
        flash('Username exists', 'danger')
        return redirect(url_for('users.list_users'))
    u = User(username=uname, role=role, email=email or None,
             otp_enabled=otp, active=True,
             employee_id=int(emp_id) if emp_id else None)
    u.set_password(pwd)
    db.session.add(u)
    db.session.commit()
    flash('User created', 'success')
    return redirect(url_for('users.list_users'))


@users_bp.route('/<int:uid>/toggle', methods=['POST'])
@login_required
@role_required('admin')
def toggle_user(uid):
    u = User.query.get_or_404(uid)
    u.active = not u.active
    db.session.commit()
    return redirect(url_for('users.list_users'))


@users_bp.route('/<int:uid>/reset-password', methods=['POST'])
@login_required
@role_required('admin')
def reset_password(uid):
    u = User.query.get_or_404(uid)
    u.set_password(request.form['new_password'])
    db.session.commit()
    flash('Password reset', 'success')
    return redirect(url_for('users.list_users'))