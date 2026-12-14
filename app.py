from flask import Flask, render_template
from flask_login import LoginManager
from flask_mail import Mail
from flask_wtf import CSRFProtect

from config import Config
from models import db, User
import auth as auth_module

login_manager = LoginManager()
mail = Mail()
csrf = CSRFProtect()


@login_manager.user_loader
def load_user(uid):
    return User.query.get(int(uid))


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    csrf.init_app(app)
    auth_module.mail = mail

    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please login'

    from auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.chairs import chairs_bp
    from routes.employees import employees_bp
    from routes.services import services_bp
    from routes.visits import visits_bp
    from routes.attendance import attendance_bp
    from routes.salary import salary_bp
    from routes.reports import reports_bp
    from routes.users import users_bp

    for bp in (auth_bp, dashboard_bp, chairs_bp, employees_bp, services_bp,
               visits_bp, attendance_bp, salary_bp, reports_bp, users_bp):
        app.register_blueprint(bp)

    @app.errorhandler(403)
    def forbidden(e):
        return render_template('error.html', code=403,
                               msg='Access denied'), 403

    @app.errorhandler(404)
    def notfound(e):
        return render_template('error.html', code=404,
                               msg='Not found'), 404

    with app.app_context():
        db.create_all()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)