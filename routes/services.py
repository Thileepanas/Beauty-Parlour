from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from decorators import role_required
from models import db, Service

services_bp = Blueprint('services', __name__, url_prefix='/services')


@services_bp.route('/')
@login_required
@role_required('admin', 'manager')
def list_services():
    services = Service.query.order_by(Service.category, Service.name).all()
    categories = sorted({s.category for s in services if s.category})
    return render_template('services.html', services=services, categories=categories)


@services_bp.route('/add', methods=['POST'])
@login_required
@role_required('admin', 'manager')
def add_service():
    db.session.add(Service(
        category=request.form.get('category'),
        name=request.form['name'],
        rate=float(request.form['rate']),
        duration_min=int(request.form.get('duration_min') or 30),
        active=True,
    ))
    db.session.commit()
    flash('Service added', 'success')
    return redirect(url_for('services.list_services'))


@services_bp.route('/<int:sid>/edit', methods=['GET', 'POST'])
@login_required
@role_required('admin', 'manager')
def edit_service(sid):
    s = Service.query.get_or_404(sid)
    if request.method == 'POST':
        s.category = request.form.get('category')
        s.name = request.form['name']
        s.rate = float(request.form['rate'])
        s.duration_min = int(request.form.get('duration_min') or 30)
        s.active = bool(request.form.get('active'))
        db.session.commit()
        flash('Service updated (future bills only)', 'success')
        return redirect(url_for('services.list_services'))
    return render_template('service_form.html', service=s)


@services_bp.route('/<int:sid>/toggle', methods=['POST'])
@login_required
@role_required('admin', 'manager')
def toggle_service(sid):
    s = Service.query.get_or_404(sid)
    s.active = not s.active
    db.session.commit()
    return redirect(url_for('services.list_services'))