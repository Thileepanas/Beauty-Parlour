"""Run once after app is set up: python seed.py"""
from datetime import date
from app import create_app
from models import db, User, Chair, Service, Employee

app = create_app()

with app.app_context():
    # Admin
    if not User.query.filter_by(username='admin').first():
        u = User(username='admin', role='admin', email='admin@parlour.local',
                 otp_enabled=False, active=True)
        u.set_password('admin123')
        db.session.add(u)

    # Manager
    if not User.query.filter_by(username='manager').first():
        u = User(username='manager', role='manager', active=True)
        u.set_password('manager123')
        db.session.add(u)

    # Receptionist
    if not User.query.filter_by(username='reception').first():
        u = User(username='reception', role='receptionist', active=True)
        u.set_password('reception123')
        db.session.add(u)

    # Chairs 1-6
    for i in range(1, 7):
        if not Chair.query.filter_by(chair_no=i).first():
            db.session.add(Chair(chair_no=i, label=f'Chair {i}', active=True))

    # Sample employees
    samples = [
        ('EMP001', 'Priya', '9876543210', 'Hair, Facial', 10, 18000),
        ('EMP002', 'Divya', '9876543211', 'Facial, Spa', 12, 20000),
        ('EMP003', 'Kavya', '9876543212', 'Haircut, Color', 8, 15000),
    ]
    for code, name, phone, spec, comm, base in samples:
        if not Employee.query.filter_by(emp_code=code).first():
            db.session.add(Employee(
                emp_code=code, name=name, phone=phone,
                specialization=spec, commission_pct=comm,
                base_salary=base, join_date=date.today(), active=True))

    # Sample services
    services = [
        ('Haircut', 'Basic Haircut', 200, 30),
        ('Haircut', 'Layer Cut', 350, 40),
        ('Hair Color', 'Global Color', 1500, 90),
        ('Facial', 'Basic Facial', 500, 45),
        ('Facial', 'Gold Facial', 1200, 60),
        ('Spa', 'Head Massage', 300, 30),
        ('Waxing', 'Full Arms', 400, 30),
        ('Threading', 'Eyebrow', 50, 10),
    ]
    for cat, name, rate, dur in services:
        if not Service.query.filter_by(name=name).first():
            db.session.add(Service(category=cat, name=name, rate=rate,
                                   duration_min=dur, active=True))

    db.session.commit()
    print('✅ Seed complete.')
    print('Logins: admin/admin123, manager/manager123, reception/reception123')