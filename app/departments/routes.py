from flask import render_template, request, jsonify
from flask_login import login_required
from app.departments import departments_bp
from app.models import Department, Employee
from app import db
from datetime import datetime


# ─────────────────────────────────────────────
# LIST
# ─────────────────────────────────────────────
@departments_bp.route('/')
@login_required
def index():
    return render_template('departments/index.html', title='Departments')


@departments_bp.route('/api/list')
@login_required
def api_list():
    draw = request.args.get('draw', 1, type=int)
    start = request.args.get('start', 0, type=int)
    length = request.args.get('length', 10, type=int)
    search_val = request.args.get('search[value]', '').strip()

    query = Department.query.filter_by(is_active=True)

    if search_val:
        query = query.filter(
            db.or_(
                Department.name.ilike(f'%{search_val}%'),
                Department.code.ilike(f'%{search_val}%'),
                Department.head_of_dept.ilike(f'%{search_val}%'),
                Department.location.ilike(f'%{search_val}%'),
            )
        )

    total = query.count()
    depts = query.order_by(Department.name).offset(start).limit(length).all()

    return jsonify({
        'draw': draw,
        'recordsTotal': Department.query.filter_by(is_active=True).count(),
        'recordsFiltered': total,
        'data': [d.to_dict() for d in depts]
    })


@departments_bp.route('/api/all')
@login_required
def api_all():
    """Return all active departments (for dropdowns)."""
    depts = Department.query.filter_by(is_active=True).order_by(Department.name).all()
    return jsonify({'success': True, 'data': [d.to_dict() for d in depts]})


# ─────────────────────────────────────────────
# CREATE
# ─────────────────────────────────────────────
@departments_bp.route('/api/create', methods=['POST'])
@login_required
def api_create():
    data = request.get_json()

    errors = {}
    if not data.get('name', '').strip():
        errors['name'] = 'Department name is required.'
    elif Department.query.filter_by(name=data['name'].strip(), is_active=True).first():
        errors['name'] = 'Department name already exists.'
    if not data.get('code', '').strip():
        errors['code'] = 'Department code is required.'
    elif Department.query.filter_by(code=data['code'].strip().upper(), is_active=True).first():
        errors['code'] = 'Department code already exists.'

    if errors:
        return jsonify({'success': False, 'errors': errors}), 422

    dept = Department(
        name=data['name'].strip(),
        code=data['code'].strip().upper(),
        description=data.get('description', '').strip(),
        head_of_dept=data.get('head_of_dept', '').strip(),
        location=data.get('location', '').strip(),
        is_active=True,
    )
    db.session.add(dept)
    db.session.commit()
    return jsonify({'success': True, 'message': f'Department {dept.name} created.', 'data': dept.to_dict()}), 201


# ─────────────────────────────────────────────
# READ (Single)
# ─────────────────────────────────────────────
@departments_bp.route('/api/<int:dept_id>')
@login_required
def api_get(dept_id):
    dept = Department.query.filter_by(id=dept_id, is_active=True).first_or_404()
    return jsonify({'success': True, 'data': dept.to_dict()})


# ─────────────────────────────────────────────
# UPDATE
# ─────────────────────────────────────────────
@departments_bp.route('/api/<int:dept_id>', methods=['PUT'])
@login_required
def api_update(dept_id):
    dept = Department.query.filter_by(id=dept_id, is_active=True).first_or_404()
    data = request.get_json()

    errors = {}
    if not data.get('name', '').strip():
        errors['name'] = 'Department name is required.'
    else:
        existing = Department.query.filter_by(name=data['name'].strip(), is_active=True).first()
        if existing and existing.id != dept_id:
            errors['name'] = 'Department name already used.'
    if not data.get('code', '').strip():
        errors['code'] = 'Department code is required.'
    else:
        existing = Department.query.filter_by(code=data['code'].strip().upper(), is_active=True).first()
        if existing and existing.id != dept_id:
            errors['code'] = 'Department code already used.'

    if errors:
        return jsonify({'success': False, 'errors': errors}), 422

    dept.name = data['name'].strip()
    dept.code = data['code'].strip().upper()
    dept.description = data.get('description', '').strip()
    dept.head_of_dept = data.get('head_of_dept', '').strip()
    dept.location = data.get('location', '').strip()
    dept.updated_at = datetime.utcnow()

    db.session.commit()
    return jsonify({'success': True, 'message': f'Department {dept.name} updated.', 'data': dept.to_dict()})


# ─────────────────────────────────────────────
# DELETE (Soft)
# ─────────────────────────────────────────────
@departments_bp.route('/api/<int:dept_id>', methods=['DELETE'])
@login_required
def api_delete(dept_id):
    dept = Department.query.filter_by(id=dept_id, is_active=True).first_or_404()
    if dept.employee_count > 0:
        return jsonify({
            'success': False,
            'message': f'Cannot delete department with {dept.employee_count} active employees. Reassign them first.'
        }), 400
    dept.is_active = False
    dept.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'success': True, 'message': f'Department {dept.name} deleted.'})


# ─────────────────────────────────────────────
# MORE MENU ACTIONS
# ─────────────────────────────────────────────
@departments_bp.route('/api/<int:dept_id>/employees')
@login_required
def api_dept_employees(dept_id):
    """Get all employees in a department."""
    dept = Department.query.filter_by(id=dept_id, is_active=True).first_or_404()
    employees = dept.employees.filter_by(is_active=True).all()
    return jsonify({
        'success': True,
        'department': dept.name,
        'data': [e.to_dict() for e in employees]
    })


@departments_bp.route('/api/<int:dept_id>/toggle-status', methods=['POST'])
@login_required
def api_toggle_status(dept_id):
    """Activate or deactivate a department."""
    dept = Department.query.filter_by(id=dept_id).first_or_404()
    dept.is_active = not dept.is_active
    dept.updated_at = datetime.utcnow()
    db.session.commit()
    status_str = 'activated' if dept.is_active else 'deactivated'
    return jsonify({'success': True, 'message': f'Department {dept.name} {status_str}.', 'is_active': dept.is_active})
