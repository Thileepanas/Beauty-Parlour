import random
from datetime import datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, login_required, current_user
from flask_mail import Message
from models import db, User, OTPCode

auth_bp = Blueprint('auth', __name__)

mail = None  # set from app


def send_otp_email(to_email, code):
    try:
        if current_app.config.get('MAIL_USERNAME'):
            msg = Message('Your OTP Code',
                          recipients=[to_email],
                          body=f'Your OTP is: {code}\nValid for 5 minutes.')
            mail.send(msg)
        else:
            print(f'[DEV] OTP for {to_email}: {code}')
    except Exception as e:
        print(f'[MAIL ERROR] {e} → code={code}')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = User.query.filter_by(username=username).first()
        if not user or not user.check_password(password):
            flash('Invalid username or password', 'danger')
            return render_template('login.html')
        if not user.active:
            flash('Account disabled', 'danger')
            return render_template('login.html')

        if user.otp_enabled and user.email:
            code = f'{random.randint(100000, 999999)}'
            expires = datetime.utcnow() + timedelta(
                minutes=current_app.config['OTP_EXPIRY_MINUTES'])
            db.session.add(OTPCode(user_id=user.id, code=code, expires_at=expires))
            db.session.commit()
            send_otp_email(user.email, code)
            request.session['pending_otp_user'] = user.id
            flash('OTP sent to your email', 'info')
            return redirect(url_for('auth.verify_otp'))

        login_user(user)
        return redirect(url_for('dashboard.index'))
    return render_template('login.html')


@auth_bp.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    uid = request.session.get('pending_otp_user')
    if not uid:
        return redirect(url_for('auth.login'))
    if request.method == 'POST':
        code = request.form.get('code', '').strip()
        rec = (OTPCode.query.filter_by(user_id=uid, code=code, used=False)
               .order_by(OTPCode.id.desc()).first())
        if not rec or rec.expires_at < datetime.utcnow():
            flash('Invalid or expired OTP', 'danger')
            return render_template('verify_otp.html')
        rec.used = True
        user = User.query.get(uid)
        db.session.commit()
        login_user(user)
        request.session.pop('pending_otp_user', None)
        return redirect(url_for('dashboard.index'))
    return render_template('verify_otp.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))