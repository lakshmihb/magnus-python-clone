from flask import render_template, request, jsonify
from flask_login import login_required, current_user
from app.employees import employees_bp
from app.models import Employee, Department
from app import db
from datetime import datetime, date
import random
import string


def generate_emp_id():
    """Generate a unique employee ID like EMP-0001."""
    last = Employee.query.order_by(Employee.id.desc()).first()
    num = (last.id + 1) if last else 1
    return f'EMP-{num:04d}'


# ─────────────────────────────────────────────
# LIST & SEARCH
# ─────────────────────────────────────────────
@employees_bp.route('/')
@login_required
def index():
    departments = Department.query.filter_by(is_active=True).order_by(Department.name).all()
    return render_template('employees/index.html',
                           title='Employees',
                           departments=departments)


@employees_bp.route('/api/list')
@login_required
def api_list():
    """DataTables server-side processing."""
    draw = request.args.get('draw', 1, type=int)
    start = request.args.get('start', 0, type=int)
    length = request.args.get('length', 10, type=int)
    search_val = request.args.get('search[value]', '').strip()
    dept_filter = request.args.get('dept_filter', '')
    status_filter = request.args.get('status_filter', '')

    query = Employee.query.filter_by(is_active=True)

    if search_val:
        query = query.filter(
            db.or_(
                Employee.first_name.ilike(f'%{search_val}%'),
                Employee.last_name.ilike(f'%{search_val}%'),
                Employee.emp_id.ilike(f'%{search_val}%'),
                Employee.email.ilike(f'%{search_val}%'),
                Employee.designation.ilike(f'%{search_val}%'),
            )
        )
    if dept_filter:
        query = query.filter(Employee.department_id == int(dept_filter))
    if status_filter:
        query = query.filter(Employee.status == status_filter)

    total = query.count()
    employees = query.order_by(Employee.created_at.desc()).offset(start).limit(length).all()

    return jsonify({
        'draw': draw,
        'recordsTotal': Employee.query.filter_by(is_active=True).count(),
        'recordsFiltered': total,
        'data': [e.to_dict() for e in employees]
    })


# ─────────────────────────────────────────────
# CREATE
# ─────────────────────────────────────────────
@employees_bp.route('/api/create', methods=['POST'])
@login_required
def api_create():
    data = request.get_json()

    # Validation
    errors = {}
    if not data.get('first_name', '').strip():
        errors['first_name'] = 'First name is required.'
    if not data.get('last_name', '').strip():
        errors['last_name'] = 'Last name is required.'
    if not data.get('email', '').strip():
        errors['email'] = 'Email is required.'
    elif Employee.query.filter_by(email=data['email'].strip(), is_active=True).first():
        errors['email'] = 'Email already exists.'
    if not data.get('department_id'):
        errors['department_id'] = 'Department is required.'
    if not data.get('designation', '').strip():
        errors['designation'] = 'Designation is required.'

    if errors:
        return jsonify({'success': False, 'errors': errors}), 422

    emp = Employee(
        emp_id=generate_emp_id(),
        first_name=data['first_name'].strip(),
        last_name=data['last_name'].strip(),
        email=data['email'].strip().lower(),
        phone=data.get('phone', '').strip(),
        gender=data.get('gender', ''),
        designation=data['designation'].strip(),
        department_id=int(data['department_id']),
        salary=float(data.get('salary', 0) or 0),
        address=data.get('address', '').strip(),
        city=data.get('city', '').strip(),
        state=data.get('state', '').strip(),
        status=data.get('status', 'Active'),
        profile_notes=data.get('profile_notes', '').strip(),
    )

    if data.get('date_of_birth'):
        emp.date_of_birth = datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date()
    if data.get('date_of_joining'):
        emp.date_of_joining = datetime.strptime(data['date_of_joining'], '%Y-%m-%d').date()
    else:
        emp.date_of_joining = date.today()

    db.session.add(emp)
    db.session.commit()

    return jsonify({'success': True, 'message': f'Employee {emp.full_name} created successfully.', 'data': emp.to_dict()}), 201


# ─────────────────────────────────────────────
# READ (Single)
# ─────────────────────────────────────────────
@employees_bp.route('/api/<int:emp_id>')
@login_required
def api_get(emp_id):
    emp = Employee.query.filter_by(id=emp_id, is_active=True).first_or_404()
    return jsonify({'success': True, 'data': emp.to_dict()})


# ─────────────────────────────────────────────
# UPDATE
# ─────────────────────────────────────────────
@employees_bp.route('/api/<int:emp_id>', methods=['PUT'])
@login_required
def api_update(emp_id):
    emp = Employee.query.filter_by(id=emp_id, is_active=True).first_or_404()
    data = request.get_json()

    # Validation
    errors = {}
    if not data.get('first_name', '').strip():
        errors['first_name'] = 'First name is required.'
    if not data.get('last_name', '').strip():
        errors['last_name'] = 'Last name is required.'
    if not data.get('email', '').strip():
        errors['email'] = 'Email is required.'
    else:
        existing = Employee.query.filter_by(email=data['email'].strip(), is_active=True).first()
        if existing and existing.id != emp_id:
            errors['email'] = 'Email already used by another employee.'
    if not data.get('department_id'):
        errors['department_id'] = 'Department is required.'
    if not data.get('designation', '').strip():
        errors['designation'] = 'Designation is required.'

    if errors:
        return jsonify({'success': False, 'errors': errors}), 422

    emp.first_name = data['first_name'].strip()
    emp.last_name = data['last_name'].strip()
    emp.email = data['email'].strip().lower()
    emp.phone = data.get('phone', '').strip()
    emp.gender = data.get('gender', emp.gender)
    emp.designation = data['designation'].strip()
    emp.department_id = int(data['department_id'])
    emp.salary = float(data.get('salary', 0) or 0)
    emp.address = data.get('address', '').strip()
    emp.city = data.get('city', '').strip()
    emp.state = data.get('state', '').strip()
    emp.status = data.get('status', emp.status)
    emp.profile_notes = data.get('profile_notes', '').strip()
    emp.updated_at = datetime.utcnow()

    if data.get('date_of_birth'):
        emp.date_of_birth = datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date()
    if data.get('date_of_joining'):
        emp.date_of_joining = datetime.strptime(data['date_of_joining'], '%Y-%m-%d').date()

    db.session.commit()
    return jsonify({'success': True, 'message': f'Employee {emp.full_name} updated successfully.', 'data': emp.to_dict()})


# ─────────────────────────────────────────────
# DELETE (Soft)
# ─────────────────────────────────────────────
@employees_bp.route('/api/<int:emp_id>', methods=['DELETE'])
@login_required
def api_delete(emp_id):
    emp = Employee.query.filter_by(id=emp_id, is_active=True).first_or_404()
    emp.is_active = False
    emp.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'success': True, 'message': f'Employee {emp.full_name} deleted successfully.'})


# ─────────────────────────────────────────────
# MORE MENU ACTIONS
# ─────────────────────────────────────────────
@employees_bp.route('/api/<int:emp_id>/toggle-status', methods=['POST'])
@login_required
def api_toggle_status(emp_id):
    """Toggle employee status: Active ↔ Inactive."""
    emp = Employee.query.filter_by(id=emp_id, is_active=True).first_or_404()
    emp.status = 'Inactive' if emp.status == 'Active' else 'Active'
    emp.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({
        'success': True,
        'message': f'Status changed to {emp.status}.',
        'new_status': emp.status
    })


@employees_bp.route('/api/<int:emp_id>/set-leave', methods=['POST'])
@login_required
def api_set_leave(emp_id):
    """Mark employee as On Leave."""
    emp = Employee.query.filter_by(id=emp_id, is_active=True).first_or_404()
    emp.status = 'On Leave'
    emp.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'success': True, 'message': 'Employee marked as On Leave.', 'new_status': 'On Leave'})


@employees_bp.route('/api/<int:emp_id>/reset-password', methods=['POST'])
@login_required
def api_reset_password(emp_id):
    """Generate and return a temporary password (simulation)."""
    emp = Employee.query.filter_by(id=emp_id, is_active=True).first_or_404()
    temp_pass = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
    # In a real app, this would email the temp password to the employee
    return jsonify({
        'success': True,
        'message': f'Temporary password generated for {emp.full_name}.',
        'temp_password': temp_pass,
        'note': 'In production, this would be emailed to the employee.'
    })


@employees_bp.route('/api/<int:emp_id>/tasks')
@login_required
def api_employee_tasks(emp_id):
    """Get all tasks assigned to an employee."""
    emp = Employee.query.filter_by(id=emp_id, is_active=True).first_or_404()
    tasks = emp.tasks.filter_by(is_active=True).order_by(db.text('created_at desc')).all()
    return jsonify({
        'success': True,
        'employee': emp.full_name,
        'data': [t.to_dict() for t in tasks]
    })
