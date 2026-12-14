from datetime import datetime, date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from decorators import role_required
from models import db, Employee, Attendance

attendance_bp = Blueprint('attendance', __name__, url_prefix='/attendance')


@attendance_bp.route('/')
@login_required
def index():
    today = date.today()
    if current_user.role == 'employee' and current_user.employee_id:
        recs = Attendance.query.filter_by(
            employee_id=current_user.employee_id).order_by(
            Attendance.date.desc()).limit(60).all()
        my_att = Attendance.query.filter_by(
            employee_id=current_user.employee_id, date=today).first()
        return render_template('attendance_self.html', recs=recs, my_att=my_att, today=today)

    if current_user.role not in ('admin', 'manager'):
        flash('Access denied', 'danger')
        return redirect(url_for('dashboard.index'))

    sel_date = request.args.get('date', today.isoformat())
    sel_date = datetime.strptime(sel_date, '%Y-%m-%d').date()
    employees = Employee.query.filter_by(active=True).order_by(Employee.emp_code).all()
    records = {a.employee_id: a for a in
               Attendance.query.filter_by(date=sel_date).all()}
    return render_template('attendance.html', employees=employees,
                           records=records, sel_date=sel_date, today=today)


@attendance_bp.route('/checkin', methods=['POST'])
@login_required
def checkin():
    if not current_user.employee_id:
        flash('No employee linked', 'danger')
        return redirect(url_for('dashboard.index'))
    today = date.today()
    rec = Attendance.query.filter_by(
        employee_id=current_user.employee_id, date=today).first()
    if rec and rec.check_in:
        flash('Already checked in', 'warning')
    elif rec:
        rec.check_in = datetime.utcnow()
        rec.status = 'present'
        db.session.commit()
        flash('Checked in', 'success')
    else:
        db.session.add(Attendance(
            employee_id=current_user.employee_id, date=today,
            check_in=datetime.utcnow(), status='present'))
        db.session.commit()
        flash('Checked in', 'success')
    return redirect(url_for('attendance.index'))


@attendance_bp.route('/checkout', methods=['POST'])
@login_required
def checkout():
    if not current_user.employee_id:
        return redirect(url_for('dashboard.index'))
    today = date.today()
    rec = Attendance.query.filter_by(
        employee_id=current_user.employee_id, date=today).first()
    if rec and rec.check_in and not rec.check_out:
        rec.check_out = datetime.utcnow()
        db.session.commit()
        flash('Checked out', 'success')
    else:
        flash('Cannot checkout', 'warning')
    return redirect(url_for('attendance.index'))


@attendance_bp.route('/mark', methods=['POST'])
@login_required
@role_required('admin', 'manager')
def mark():
    emp_id = int(request.form['employee_id'])
    d = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
    status = request.form['status']
    rec = Attendance.query.filter_by(employee_id=emp_id, date=d).first()
    if not rec:
        rec = Attendance(employee_id=emp_id, date=d)
        db.session.add(rec)
    rec.status = status
    if status == 'absent':
        rec.check_in = None
        rec.check_out = None
    elif status == 'present' and not rec.check_in:
        rec.check_in = datetime.combine(d, datetime.min.time().replace(hour=10))
    db.session.commit()
    flash('Attendance marked', 'success')
    return redirect(url_for('attendance.index', date=d.isoformat()))