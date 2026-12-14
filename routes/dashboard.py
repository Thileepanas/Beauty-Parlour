from datetime import datetime, date
from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models import db, Chair, Visit, Employee, Attendance, SalarySlip

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def index():
    chairs = Chair.query.filter_by(active=True).order_by(Chair.chair_no).all()
    today = date.today()
    start = datetime.combine(today, datetime.min.time())
    end = datetime.combine(today, datetime.max.time())

    today_visits = Visit.query.filter(Visit.in_time.between(start, end)).all()
    completed = [v for v in today_visits if v.status == 'completed']
    revenue = sum(v.total or 0 for v in completed)

    stats = {
        'total_chairs': len(chairs),
        'occupied': sum(1 for c in chairs if c.status == 'occupied'),
        'free': sum(1 for c in chairs if c.status == 'free'),
        'today_visits': len(today_visits),
        'today_revenue': revenue,
        'active_employees': Employee.query.filter_by(active=True).count(),
    }

    # current user's today attendance (if employee)
    my_att = None
    if current_user.employee_id:
        my_att = Attendance.query.filter_by(
            employee_id=current_user.employee_id, date=today).first()

    return render_template('dashboard.html', chairs=chairs, stats=stats, my_att=my_att)


@dashboard_bp.route('/api/chair-status')
@login_required
def chair_status_api():
    chairs = Chair.query.filter_by(active=True).order_by(Chair.chair_no).all()
    data = []
    for c in chairs:
        active_visit = (Visit.query.filter_by(chair_id=c.id, status='in_progress')
                        .order_by(Visit.id.desc()).first())
        data.append({
            'id': c.id, 'chair_no': c.chair_no, 'label': c.label,
            'status': c.status,
            'employee': active_visit.employee.name if active_visit and active_visit.employee else None,
            'customer': active_visit.customer_name if active_visit else None,
            'in_time': active_visit.in_time.strftime('%H:%M') if active_visit else None,
            'visit_id': active_visit.id if active_visit else None,
        })
    return {'chairs': data}