from datetime import datetime, date, timedelta
from flask import Blueprint, render_template, request
from flask_login import login_required
from decorators import role_required
from models import db, Visit, VisitItem, Employee, Service, Attendance
from sqlalchemy import func

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')


def _default_range():
    today = date.today()
    return today.replace(day=1), today


@reports_bp.route('/')
@login_required
@role_required('admin', 'manager', 'receptionist')
def index():
    d1, d2 = _default_range()
    start = request.args.get('start', d1.isoformat())
    end = request.args.get('end', d2.isoformat())
    s_dt = datetime.strptime(start, '%Y-%m-%d')
    e_dt = datetime.strptime(end, '%Y-%m-%d').replace(hour=23, minute=59, second=59)

    completed = Visit.query.filter(
        Visit.status == 'completed',
        Visit.in_time.between(s_dt, e_dt)).all()

    total_rev = sum(v.total or 0 for v in completed)
    total_services = sum(len(v.items) for v in completed)

    # employee-wise
    emp_map = {}
    for v in completed:
        name = v.employee.name if v.employee else '—'
        code = v.employee.emp_code if v.employee else ''
        key = f'{code} {name}'.strip()
        row = emp_map.setdefault(key, {'count': 0, 'revenue': 0.0})
        row['count'] += 1
        row['revenue'] += v.total or 0

    # service popularity
    svc_rows = (db.session.query(
                    VisitItem.service_name_snap,
                    func.sum(VisitItem.qty).label('qty'),
                    func.sum(VisitItem.rate_snap * VisitItem.qty).label('amt'))
                .join(Visit, Visit.id == VisitItem.visit_id)
                .filter(Visit.status == 'completed',
                        Visit.in_time.between(s_dt, e_dt))
                .group_by(VisitItem.service_name_snap)
                .order_by(func.sum(VisitItem.rate_snap * VisitItem.qty).desc())
                .limit(10).all())

    # attendance summary
    att_rows = (db.session.query(
                    Employee.emp_code, Employee.name,
                    func.count(Attendance.id).label('days'),
                    func.sum(db.case((Attendance.status == 'present', 1), else_=0)).label('present'),
                    func.sum(db.case((Attendance.status == 'absent', 1), else_=0)).label('absent'))
                .join(Attendance, Attendance.employee_id == Employee.id)
                .filter(Attendance.date.between(s_dt.date(), e_dt.date()))
                .group_by(Employee.id).all())

    return render_template('reports.html',
                           start=start, end=end,
                           total_rev=total_rev, total_visits=len(completed),
                           total_services=total_services,
                           emp_stats=emp_map, svc_stats=svc_rows,
                           att_stats=att_rows)