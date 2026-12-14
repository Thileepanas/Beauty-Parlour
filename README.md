# 💇‍♀️ Disha Studio — Beauty Parlour Management System

A complete, production-ready parlour management web application built with **Flask**, **SQLite**, and **Jinja2**.

## ✨ Features

- 🪑 **Live Chair Dashboard** — real-time chair/cell status (auto-refresh)
- 👩‍🎨 **Employee Management** — auto Emp ID, specialization, commission %, base salary
- ✂️ **Service Menu** — category-wise services, dynamic rate editing (old bills safe via snapshot)
- 🧾 **Visit & Billing** — assign chair + employee, multi-service, discount, payment mode, printable invoice
- 🕒 **Attendance** — employee self check-in/out + admin manual mark (Present / Absent / Half-day / Leave)
- 💰 **Salary Slips** — auto calculation: Base + Commission − Absent Deduction
- 📊 **Reports** — revenue, visits, top services, employee performance, attendance summary (Chart.js)
- 🔐 **Security** — Role-Based Access Control (RBAC), CSRF protection, password hashing, Email OTP 2FA

## 👥 Roles & Permissions

| Role | Access |
|------|--------|
| **Admin** | Everything (users, employees, services, reports, salary) |
| **Manager** | Chairs, services, visits, attendance, salary, reports |
| **Receptionist** | Chairs, new visit, billing, reports |
| **Employee** | Own attendance, own salary, dashboard |

## 🛠️ Tech Stack

- **Backend:** Python 3, Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF, Flask-Mail
- **Database:** SQLite (local file)
- **Frontend:** HTML5, CSS3 (custom design system), Vanilla JS, Jinja2, Chart.js, Font Awesome

## 🚀 Setup & Run

```bash
# 1. Clone
git clone https://github.com/Thileepanas/Beauty-Parlour.git
cd Beauty-Parlour

# 2. Virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Seed initial data (chairs, services, employees, admin)
python seed.py

# 5. Run
python app.py