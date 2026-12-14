from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from decorators import role_required
from models import db, Chair, Employee, Service, Customer, Visit, VisitItem

visits_bp = Blueprint('visits', __name__, url_prefix='/visits')


@visits_bp.route('/new', methods=['GET', 'POST'])
@login_required
@role_required('admin', 'manager', 'receptionist')
def new_visit():
    if request.method == 'POST':
        try:
            chair_id = int(request.form['chair_id'])
            employee_id = int(request.form['employee_id'])
            customer_name = request.form.get('customer_name', '').strip()
            phone = request.form.get('phone', '').strip()
            service_ids = request.form.getlist('service_ids')

            chair = Chair.query.get_or_404(chair_id)
            if chair.status == 'occupied':
                flash('Chair already occupied', 'danger')
                return redirect(url_for('visits.new_visit'))

            customer = None
            if phone:
                customer = Customer.query.filter_by(phone=phone).first()
                if not customer:
                    customer = Customer(name=customer_name, phone=phone)
                    db.session.add(customer)
                    db.session.flush()

            visit = Visit(
                chair_id=chair_id, employee_id=employee_id,
                customer_id=customer.id if customer else None,
                customer_name=customer_name, in_time=datetime.utcnow(),
                status='in_progress', created_by=current_user.id,
            )
            db.session.add(visit)
            db.session.flush()

            subtotal = 0.0
            for sid in service_ids:
                svc = Service.query.get(int(sid))
                if svc:
                    item = VisitItem(
                        visit_id=visit.id, service_id=svc.id,
                        service_name_snap=svc.name, rate_snap=svc.rate, qty=1,
                    )
                    db.session.add(item)
                    subtotal += svc.rate

            visit.subtotal = subtotal
            visit.total = subtotal
            chair.status = 'occupied'
            db.session.commit()
            flash('Visit started', 'success')
            return redirect(url_for('visits.visit_detail', vid=visit.id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {e}', 'danger')

    chairs = Chair.query.filter_by(active=True, status='free').all()
    employees = Employee.query.filter_by(active=True).all()
    services = Service.query.filter_by(active=True).order_by(Service.category, Service.name).all()
    return render_template('new_visit.html', chairs=chairs, employees=employees,
                           services=services)


@visits_bp.route('/<int:vid>')
@login_required
def visit_detail(vid):
    v = Visit.query.get_or_404(vid)
    services = Service.query.filter_by(active=True).all()
    return render_template('visit_detail.html', visit=v, services=services)


@visits_bp.route('/<int:vid>/add-service', methods=['POST'])
@login_required
@role_required('admin', 'manager', 'receptionist')
def add_service(vid):
    v = Visit.query.get_or_404(vid)
    if v.status != 'in_progress':
        flash('Cannot modify completed visit', 'warning')
        return redirect(url_for('visits.visit_detail', vid=vid))
    sid = int(request.form['service_id'])
    svc = Service.query.get_or_404(sid)
    db.session.add(VisitItem(
        visit_id=v.id, service_id=svc.id,
        service_name_snap=svc.name, rate_snap=svc.rate, qty=1,
    ))
    v.subtotal = sum(i.rate_snap * i.qty for i in v.items) + svc.rate
    v.total = v.subtotal - v.discount
    db.session.commit()
    flash('Service added', 'success')
    return redirect(url_for('visits.visit_detail', vid=vid))


@visits_bp.route('/<int:vid>/checkout', methods=['POST'])
@login_required
@role_required('admin', 'manager', 'receptionist')
def checkout(vid):
    v = Visit.query.get_or_404(vid)
    if v.status != 'in_progress':
        return redirect(url_for('visits.visit_detail', vid=vid))

    discount_raw = float(request.form.get('discount') or 0)
    discount_type = request.form.get('discount_type', 'amount')
    subtotal = v.subtotal or 0
    if discount_type == 'percent':
        discount = subtotal * (discount_raw / 100.0)
    else:
        discount = discount_raw

    v.discount = round(discount, 2)
    v.total = round(subtotal - discount, 2)
    v.payment_mode = request.form.get('payment_mode', 'cash')
    v.out_time = datetime.utcnow()
    v.status = 'completed'
    v.notes = request.form.get('notes', '')
    if v.chair:
        v.chair.status = 'free'
    db.session.commit()
    flash(f'Bill generated: ₹{v.total}', 'success')
    return redirect(url_for('visits.visit_detail', vid=vid))


@visits_bp.route('/<int:vid>/cancel', methods=['POST'])
@login_required
@role_required('admin', 'manager')
def cancel_visit(vid):
    v = Visit.query.get_or_404(vid)
    v.status = 'cancelled'
    v.out_time = datetime.utcnow()
    if v.chair:
        v.chair.status = 'free'
    db.session.commit()
    flash('Visit cancelled', 'warning')
    return redirect(url_for('visits.visit_detail', vid=vid))


@visits_bp.route('/')
@login_required
@role_required('admin', 'manager', 'receptionist')
def list_visits():
    visits = Visit.query.order_by(Visit.in_time.desc()).limit(100).all()
    return render_template('visits_list.html', visits=visits)