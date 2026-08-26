from flask import render_template, jsonify
from flask_login import login_required, current_user
from app.main import main_bp
from app.models import Employee, Task, Department, User
from app import db
from datetime import date, timedelta
from sqlalchemy import func


@main_bp.route('/')
@main_bp.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', title='Dashboard')


@main_bp.route('/api/dashboard/stats')
@login_required
def dashboard_stats():
    """Return all dashboard KPI statistics as JSON."""
    today = date.today()
    thirty_days_ago = today - timedelta(days=30)

    # Employee stats
    total_employees = Employee.query.filter_by(is_active=True).count()
    active_employees = Employee.query.filter_by(status='Active', is_active=True).count()
    inactive_employees = Employee.query.filter_by(status='Inactive', is_active=True).count()
    on_leave = Employee.query.filter_by(status='On Leave', is_active=True).count()
    new_hires = Employee.query.filter(
        Employee.is_active == True,
        Employee.date_of_joining >= thirty_days_ago
    ).count()

    # Task stats
    total_tasks = Task.query.filter_by(is_active=True).count()
    open_tasks = Task.query.filter_by(status='Open', is_active=True).count()
    in_progress = Task.query.filter_by(status='In Progress', is_active=True).count()
    completed_tasks = Task.query.filter_by(status='Completed', is_active=True).count()
    overdue_tasks = Task.query.filter(
        Task.is_active == True,
        Task.status.notin_(['Completed', 'Cancelled']),
        Task.due_date < today
    ).count()

    # Department stats
    total_departments = Department.query.filter_by(is_active=True).count()

    # Task priority breakdown
    priority_data = db.session.query(
        Task.priority, func.count(Task.id)
    ).filter_by(is_active=True).group_by(Task.priority).all()

    # Department employee distribution
    dept_data = db.session.query(
        Department.name, func.count(Employee.id)
    ).join(Employee, Employee.department_id == Department.id) \
     .filter(Employee.is_active == True) \
     .group_by(Department.name).all()

    # Task status breakdown
    status_data = db.session.query(
        Task.status, func.count(Task.id)
    ).filter_by(is_active=True).group_by(Task.status).all()

    # Monthly task completion (last 6 months)
    monthly_data = []
    for i in range(5, -1, -1):
        month_start = (today.replace(day=1) - timedelta(days=i * 30))
        month_start = month_start.replace(day=1)
        if month_start.month == 12:
            month_end = month_start.replace(year=month_start.year + 1, month=1, day=1)
        else:
            month_end = month_start.replace(month=month_start.month + 1, day=1)

        count = Task.query.filter(
            Task.status == 'Completed',
            Task.completed_date >= month_start,
            Task.completed_date < month_end
        ).count()
        monthly_data.append({
            'month': month_start.strftime('%b %Y'),
            'count': count
        })

    # Recent activities (latest tasks + employees)
    recent_tasks = Task.query.filter_by(is_active=True)\
        .order_by(Task.created_at.desc()).limit(5).all()
    recent_employees = Employee.query.filter_by(is_active=True)\
        .order_by(Employee.created_at.desc()).limit(5).all()

    return jsonify({
        'kpis': {
            'total_employees': total_employees,
            'active_employees': active_employees,
            'inactive_employees': inactive_employees,
            'on_leave': on_leave,
            'new_hires': new_hires,
            'total_tasks': total_tasks,
            'open_tasks': open_tasks,
            'in_progress': in_progress,
            'completed_tasks': completed_tasks,
            'overdue_tasks': overdue_tasks,
            'total_departments': total_departments,
        },
        'charts': {
            'priority_breakdown': [{'label': p, 'count': c} for p, c in priority_data],
            'dept_distribution': [{'dept': d, 'count': c} for d, c in dept_data],
            'status_breakdown': [{'status': s, 'count': c} for s, c in status_data],
            'monthly_completions': monthly_data,
        },
        'recent': {
            'tasks': [t.to_dict() for t in recent_tasks],
            'employees': [e.to_dict() for e in recent_employees],
        }
    })
