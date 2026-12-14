from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from decorators import role_required
from models import db, Chair

chairs_bp = Blueprint('chairs', __name__, url_prefix='/chairs')


@chairs_bp.route('/')
@login_required
@role_required('admin', 'manager', 'receptionist')
def list_chairs():
    chairs = Chair.query.order_by(Chair.chair_no).all()
    return render_template('chairs.html', chairs=chairs)


@chairs_bp.route('/add', methods=['POST'])
@login_required
@role_required('admin', 'manager')
def add_chair():
    try:
        no = int(request.form.get('chair_no'))
        label = request.form.get('label', '').strip() or f'Chair {no}'
        db.session.add(Chair(chair_no=no, label=label))
        db.session.commit()
        flash('Chair added', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('chairs.list_chairs'))


@chairs_bp.route('/<int:cid>/status', methods=['POST'])
@login_required
@role_required('admin', 'manager', 'receptionist')
def update_status(cid):
    c = Chair.query.get_or_404(cid)
    new_status = request.form.get('status')
    if new_status in ('free', 'cleaning'):
        c.status = new_status
        db.session.commit()
        flash('Chair status updated', 'success')
    return redirect(url_for('chairs.list_chairs'))


@chairs_bp.route('/<int:cid>/toggle', methods=['POST'])
@login_required
@role_required('admin', 'manager')
def toggle_chair(cid):
    c = Chair.query.get_or_404(cid)
    c.active = not c.active
    db.session.commit()
    return redirect(url_for('chairs.list_chairs'))