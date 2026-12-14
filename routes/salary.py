import calendar
from datetime import datetime, date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from decorators import role_required
from models import (db, Employee, Attendance, Visit, VisitItem,
                    SalarySlip)
from sqlalchemy import func

salary_bp = Blueprint('salary', __name__, url_prefix='/salary')


def _calc_slip(emp, month, year):
    """Salary calculation for an employee-month."""
    start = datetime(year, month, 1)
    last_day = calendar.monthrange(year, month)[1]
    end = datetime(year, month, last_day, 23, 59, 59)

    # commission = sum(visit_item rate * qty) * commission_pct/100 for completed visits
    rows = (db.session.query(VisitItem.rate_snap, VisitItem.qty)
            .join(Visit, Visit.id == VisitItem.visit_id)
            .filter(Visit.employee_id == emp.id,
                    Visit.status == 'completed',
                    Visit.in_time.between(start, end)).all())
    service_total = sum(r[0] * r[1] for r in rows)
    commission = round(service_total * (emp.commission_pct / 100.0), 2)

    # absent days
    absent_days = Attendance.query.filter(
        Attendance.employee_id == emp.id,
        Attendance.date.between(start.date(), end.date()),
        Attendance.status == 'absent').count()

    per_day = emp.base_salary / 30.0 if emp.base_salary else 0
    absent_deduction = round(per_day * absent_days, 2)

    net = round(emp.base_salary + commission - absent_deduction, 2)

    return {
        'base_salary': emp.base_salary, 'commission': commission,
        'absent_deduction': absent_deduction, 'absent_days': absent_days,
        'net_salary': net, 'service_total': service_total,
    }


@salary_bp.route('/')
@login_required
def index():
    now = date.today()
    if current_user.role == 'employee' and current_user.employee_id:
        slips = SalarySlip.query.filter_by(
            employee_id=current_user.employee_id).order_by(
            SalarySlip.year.desc(), SalarySlip.month.desc()).all()
        return render_template('salary_self.html', slips=slips)

    if current_user.role not in ('admin', 'manager'):
        flash('Access denied', 'danger')
        return redirect(url_for('dashboard.index'))

    month = int(request.args.get('month', now.month))
    year = int(request.args.get('year', now.year))
    slips = SalarySlip.query.filter_by(month=month, year=year).all()
    return render_template('salary.html', slips=slips, month=month, year=year)


@salary_bp.route('/generate', methods=['POST'])
@login_required
@role_required('admin', 'manager')
def generate():
    month = int(request.form['month'])
    year = int(request.form['year'])
    employees = Employee.query.filter_by(active=True).all()
    count = 0
    for emp in employees:
        existing = SalarySlip.query.filter_by(
            employee_id=emp.id, month=month, year=year).first()
        if existing and existing.paid_status == 'paid':
            continue
        calc = _calc_slip(emp, month, year)
        if existing:
            existing.base_salary = calc['base_salary']
            existing.commission = calc['commission']
            existing.absent_deduction = calc['absent_deduction']
            existing.net_salary = calc['net_salary']
        else:
            db.session.add(SalarySlip(
                employee_id=emp.id, month=month, year=year,
                base_salary=calc['base_salary'],
                commission=calc['commission'],
                absent_deduction=calc['absent_deduction'],
                net_salary=calc['net_salary'],
            ))
        count += 1
    db.session.commit()
    flash(f'Generated {count} salary slips', 'success')
    return redirect(url_for('salary.index', month=month, year=year))


@salary_bp.route('/<int:sid>')
@login_required
def detail(sid):
    slip = SalarySlip.query.get_or_404(sid)
    if current_user.role == 'employee' and current_user.employee_id != slip.employee_id:
        flash('Access denied', 'danger')
        return redirect(url_for('salary.index'))
    return render_template('salary_detail.html', slip=slip)


@salary_bp.route('/<int:sid>/pay', methods=['POST'])
@login_required
@role_required('admin', 'manager')
def mark_paid(sid):
    slip = SalarySlip.query.get_or_404(sid)
    slip.paid_status = 'paid'
    slip.paid_at = datetime.utcnow()
    slip.other_deduction = float(request.form.get('other_deduction') or 0)
    slip.net_salary = round(slip.base_salary + slip.commission
                            - slip.absent_deduction - slip.other_deduction, 2)
    db.session.commit()
    flash('Marked as paid', 'success')
    return redirect(url_for('salary.detail', sid=sid))