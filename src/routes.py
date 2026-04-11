from flask import render_template, redirect, url_for, Blueprint, request, flash, session, jsonify, abort, g
from src.models import Admin, Employee
from src.db import db
from flask_login import current_user, login_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash   
from functools import wraps



routes = Blueprint('routes', __name__)  

from functools import wraps


# ----------------------------------
# Login Required Decorator
# ----------------------------------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_id'):
            flash("Please login first!", "warning")
            return redirect(url_for('routes.login'))
        return f(*args, **kwargs)
    return decorated_function

# ----------------------------------
# Authentication Routes
# ----------------------------------
@routes.route('/signup', methods=['GET', 'POST'])
def register():
    #print("SIGN-UP ROUTE TRIGGERED............")
    if request.method == 'POST':
        first_name = request.form['first_name'].strip()
        last_name = request.form['last_name'].strip()
        email = request.form['email'].strip().lower()
        password = request.form['password']

        if Admin.query.filter(Admin.email == email).first():
            flash("Email already registered.", "warning")
            return redirect(url_for('routes.register'))

        # Create user with 0.00 balance and a generated bank account
        admin = Admin(
            first_name=first_name,
            last_name=last_name,
            email=email,
            password=password
        )

        db.session.add(admin)
        db.session.commit()
        print(admin)

        login_user(admin)
        flash("Registration successful.", "success")
        return redirect(url_for('routes.dashboard'))

    return render_template('signup.html')



@routes.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['username']
        password = request.form['password']
        admin = Admin.query.filter_by(email=email).first()
        if admin and check_password_hash(admin.password, password):
            login_user(admin)
            session['admin_id'] = admin.id
            flash("Login successful!", "success")
            return redirect(url_for('routes.dashboard'))
        else:
            flash("Invalid username or password", "danger")
            return redirect(url_for('routes.login'))
    return render_template('login.html')


@routes.route('/logout')
@login_required
def logout():
    logout_user()
    session.pop('admin_id', None)
    flash("Logged out successfully!", "success")
    return redirect(url_for('routes.login'))

# ----------------------------------
# UI Endpoints (CRUD)
# ----------------------------------
@routes.route('/')
@login_required
def dashboard():
    employees = Employee.query.all()
    return render_template('dashboard.html', employees=employees)


@routes.route('/add', methods=['GET', 'POST'])
@login_required
def add_employee():
    if request.method == 'POST':
        try:
            employee = Employee(
                employee_id=request.form['employee_id'],
                first_name=request.form['first_name'],
                last_name=request.form['last_name'],
                email=request.form['email'],
                position=request.form['position'],
                department=request.form['department'],
                salary=request.form['salary'],
                remark=request.form['remark']
            )
        
            db.session.add(employee)
            db.session.commit()
            flash("Employee added successfully!", "success")
            return redirect(url_for('routes.dashboard'))
        except Exception as e:
            db.session.rollback()
            flash("Error adding employee please Try again later!")
            print("Error:" + str(e))
            return redirect(url_for('routes.add_employee'))
    return render_template('add_employee.html')
    

@routes.route('/update/<int:id>', methods=['GET', 'POST'])
@login_required
def update_employee(id):
    employee = Employee.query.get_or_404(id)
    if request.method == 'POST':
        employee.employee_id = request.form['employee_id']
        employee.first_name = request.form['first_name']
        employee.last_name = request.form['last_name']
        employee.email = request.form['email']
        employee.department = request.form['department']
        employee.position = request.form['position']
        employee.salary = request.form['salary']
        employee.remark = request.form['remark']
        db.session.commit()
        flash("Employee updated successfully!", "success")
        return redirect(url_for('routes.dashboard'))
    return render_template('update_employee.html', employee=employee)


@routes.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete_employee(id):
    employee = Employee.query.get_or_404(id)
    db.session.delete(employee)
    db.session.commit()
    flash("Employee deleted successfully!", "success")
    return redirect(url_for('routes.dashboard'))


# ----------------------------------
# API Endpoints
# ----------------------------------
@routes.route('/api/employees', methods=['GET'])
@login_required
def api_get_employees():
    employees = Employee.query.all()
    return jsonify([emp.to_dict() for emp in employees])


@routes.route('/api/employees/<int:id>', methods=['GET'])
@login_required
def api_get_employee(id):
    employee = Employee.query.get_or_404(id)
    return jsonify(employee.to_dict())


@routes.route('/api/employees', methods=['POST'])
@login_required
def api_add_employee():
    data = request.json
    employee = Employee(
        first_name=data['first_name'],
        last_name=data['last_name'],
        email=data['email'],
        department=data['department'],
        position=data['position'],
        salary=data['salary'],
        remark=data['remark'] 
    )
    db.session.add(employee)
    db.session.commit()
    return jsonify(employee.to_dict()), 201


@routes.route('/api/employees/<int:id>', methods=['PUT'])
@login_required
def api_update_employee(id):
    employee = Employee.query.get_or_404(id)
    data = request.json
    employee.employee_id = data.get('employee_id', employee.employee_id)
    employee.first_name = data.get('first_name', employee.first_name)
    employee.last_name = data.get('last_name', employee.last_name)
    employee.email = data.get('email', employee.email)
    employee.department = data.get('department', employee.department)
    employee.position = data.get('position', employee.position)
    employee.salary = data.get('salary', employee.salary)   
    employee.remark = data.get('remark', employee.remark)
    employee.updated_at = data.get('updated_at', employee.updated_at)
    db.session.commit()
    return jsonify(employee.to_dict())


@routes.route('/api/employees/<int:id>', methods=['DELETE'])
@login_required
def api_delete_employee(id):
    employee = Employee.query.get_or_404(id)
    db.session.delete(employee)
    db.session.commit()
    return jsonify({"message": "Employee deleted successfully."})
