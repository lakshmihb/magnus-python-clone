from flask import render_template, request, jsonify
from flask_login import login_required, current_user
from app.tasks import tasks_bp
from app.models import Task, Employee
from app import db
from datetime import datetime, date


def generate_task_code():
    last = Task.query.order_by(Task.id.desc()).first()
    num = (last.id + 1) if last else 1
    return f'TASK-{num:05d}'


VALID_STATUSES = ['Open', 'In Progress', 'Review', 'Completed', 'Cancelled']
VALID_PRIORITIES = ['Low', 'Medium', 'High', 'Critical']


# ─────────────────────────────────────────────
# LIST
# ─────────────────────────────────────────────
@tasks_bp.route('/')
@login_required
def index():
    employees = Employee.query.filter_by(is_active=True, status='Active')\
        .order_by(Employee.first_name).all()
    return render_template('tasks/index.html', title='Tasks', employees=employees)


@tasks_bp.route('/api/list')
@login_required
def api_list():
    draw = request.args.get('draw', 1, type=int)
    start = request.args.get('start', 0, type=int)
    length = request.args.get('length', 10, type=int)
    search_val = request.args.get('search[value]', '').strip()
    status_filter = request.args.get('status_filter', '')
    priority_filter = request.args.get('priority_filter', '')
    assignee_filter = request.args.get('assignee_filter', '')

    query = Task.query.filter_by(is_active=True)

    if search_val:
        query = query.filter(
            db.or_(
                Task.title.ilike(f'%{search_val}%'),
                Task.task_code.ilike(f'%{search_val}%'),
                Task.category.ilike(f'%{search_val}%'),
                Task.description.ilike(f'%{search_val}%'),
            )
        )
    if status_filter:
        query = query.filter(Task.status == status_filter)
    if priority_filter:
        query = query.filter(Task.priority == priority_filter)
    if assignee_filter:
        query = query.filter(Task.assigned_to_id == int(assignee_filter))

    total = query.count()
    tasks = query.order_by(Task.created_at.desc()).offset(start).limit(length).all()

    return jsonify({
        'draw': draw,
        'recordsTotal': Task.query.filter_by(is_active=True).count(),
        'recordsFiltered': total,
        'data': [t.to_dict() for t in tasks]
    })


# ─────────────────────────────────────────────
# CREATE
# ─────────────────────────────────────────────
@tasks_bp.route('/api/create', methods=['POST'])
@login_required
def api_create():
    data = request.get_json()

    errors = {}
    if not data.get('title', '').strip():
        errors['title'] = 'Task title is required.'
    if data.get('priority') and data['priority'] not in VALID_PRIORITIES:
        errors['priority'] = 'Invalid priority value.'
    if data.get('status') and data['status'] not in VALID_STATUSES:
        errors['status'] = 'Invalid status value.'

    if errors:
        return jsonify({'success': False, 'errors': errors}), 422

    task = Task(
        task_code=generate_task_code(),
        title=data['title'].strip(),
        description=data.get('description', '').strip(),
        assigned_to_id=int(data['assigned_to_id']) if data.get('assigned_to_id') else None,
        created_by_id=current_user.id,
        priority=data.get('priority', 'Medium'),
        status=data.get('status', 'Open'),
        category=data.get('category', '').strip(),
        estimated_hours=float(data.get('estimated_hours', 0) or 0),
        tags=data.get('tags', '').strip(),
    )
    if data.get('due_date'):
        task.due_date = datetime.strptime(data['due_date'], '%Y-%m-%d').date()

    db.session.add(task)
    db.session.commit()
    return jsonify({'success': True, 'message': f'Task {task.task_code} created.', 'data': task.to_dict()}), 201


# ─────────────────────────────────────────────
# READ (Single)
# ─────────────────────────────────────────────
@tasks_bp.route('/api/<int:task_id>')
@login_required
def api_get(task_id):
    task = Task.query.filter_by(id=task_id, is_active=True).first_or_404()
    return jsonify({'success': True, 'data': task.to_dict()})


# ─────────────────────────────────────────────
# UPDATE
# ─────────────────────────────────────────────
@tasks_bp.route('/api/<int:task_id>', methods=['PUT'])
@login_required
def api_update(task_id):
    task = Task.query.filter_by(id=task_id, is_active=True).first_or_404()
    data = request.get_json()

    errors = {}
    if not data.get('title', '').strip():
        errors['title'] = 'Task title is required.'
    if errors:
        return jsonify({'success': False, 'errors': errors}), 422

    task.title = data['title'].strip()
    task.description = data.get('description', '').strip()
    task.assigned_to_id = int(data['assigned_to_id']) if data.get('assigned_to_id') else None
    task.priority = data.get('priority', task.priority)
    task.status = data.get('status', task.status)
    task.category = data.get('category', '').strip()
    task.estimated_hours = float(data.get('estimated_hours', 0) or 0)
    task.actual_hours = float(data.get('actual_hours', 0) or 0)
    task.tags = data.get('tags', '').strip()
    task.updated_at = datetime.utcnow()

    if data.get('due_date'):
        task.due_date = datetime.strptime(data['due_date'], '%Y-%m-%d').date()
    if task.status == 'Completed' and not task.completed_date:
        task.completed_date = date.today()

    db.session.commit()
    return jsonify({'success': True, 'message': f'Task {task.task_code} updated.', 'data': task.to_dict()})


# ─────────────────────────────────────────────
# DELETE (Soft)
# ─────────────────────────────────────────────
@tasks_bp.route('/api/<int:task_id>', methods=['DELETE'])
@login_required
def api_delete(task_id):
    task = Task.query.filter_by(id=task_id, is_active=True).first_or_404()
    task.is_active = False
    task.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'success': True, 'message': f'Task {task.task_code} deleted.'})


# ─────────────────────────────────────────────
# MORE MENU ACTIONS
# ─────────────────────────────────────────────
@tasks_bp.route('/api/<int:task_id>/mark-complete', methods=['POST'])
@login_required
def api_mark_complete(task_id):
    """Mark a task as Completed."""
    task = Task.query.filter_by(id=task_id, is_active=True).first_or_404()
    if task.status == 'Completed':
        return jsonify({'success': False, 'message': 'Task is already completed.'}), 400
    task.status = 'Completed'
    task.completed_date = date.today()
    task.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'success': True, 'message': f'Task {task.task_code} marked as Completed.', 'data': task.to_dict()})


@tasks_bp.route('/api/<int:task_id>/change-priority', methods=['POST'])
@login_required
def api_change_priority(task_id):
    """Change task priority."""
    task = Task.query.filter_by(id=task_id, is_active=True).first_or_404()
    data = request.get_json()
    new_priority = data.get('priority', '')
    if new_priority not in VALID_PRIORITIES:
        return jsonify({'success': False, 'message': 'Invalid priority.'}), 400
    task.priority = new_priority
    task.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'success': True, 'message': f'Priority changed to {new_priority}.', 'new_priority': new_priority})


@tasks_bp.route('/api/<int:task_id>/change-status', methods=['POST'])
@login_required
def api_change_status(task_id):
    """Change task status."""
    task = Task.query.filter_by(id=task_id, is_active=True).first_or_404()
    data = request.get_json()
    new_status = data.get('status', '')
    if new_status not in VALID_STATUSES:
        return jsonify({'success': False, 'message': 'Invalid status.'}), 400
    task.status = new_status
    if new_status == 'Completed' and not task.completed_date:
        task.completed_date = date.today()
    task.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'success': True, 'message': f'Status changed to {new_status}.', 'new_status': new_status})


@tasks_bp.route('/api/<int:task_id>/reassign', methods=['POST'])
@login_required
def api_reassign(task_id):
    """Reassign task to a different employee."""
    task = Task.query.filter_by(id=task_id, is_active=True).first_or_404()
    data = request.get_json()
    new_assignee_id = data.get('assigned_to_id')
    if not new_assignee_id:
        return jsonify({'success': False, 'message': 'Assignee is required.'}), 400
    emp = Employee.query.filter_by(id=int(new_assignee_id), is_active=True).first()
    if not emp:
        return jsonify({'success': False, 'message': 'Employee not found.'}), 404
    task.assigned_to_id = emp.id
    task.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'success': True, 'message': f'Task reassigned to {emp.full_name}.', 'data': task.to_dict()})
