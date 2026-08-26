import csv
import io
from flask import render_template, request, jsonify, make_response
from flask_login import login_required
from app.reports import reports_bp
from app.models import Employee, Task, Department
from app import db
from sqlalchemy import func
from datetime import datetime, date


@reports_bp.route('/')
@login_required
def index():
    return render_template('reports/index.html', title='Reports & Analytics')


@reports_bp.route('/api/employee-report')
@login_required
def employee_report():
    """Employee report with filters."""
    dept_id = request.args.get('dept_id', '')
    status = request.args.get('status', '')
    gender = request.args.get('gender', '')

    query = Employee.query.filter_by(is_active=True)
    if dept_id:
        query = query.filter(Employee.department_id == int(dept_id))
    if status:
        query = query.filter(Employee.status == status)
    if gender:
        query = query.filter(Employee.gender == gender)

    employees = query.order_by(Employee.first_name).all()
    return jsonify({'success': True, 'count': len(employees), 'data': [e.to_dict() for e in employees]})


@reports_bp.route('/api/task-report')
@login_required
def task_report():
    """Task report with filters."""
    status = request.args.get('status', '')
    priority = request.args.get('priority', '')
    assignee_id = request.args.get('assignee_id', '')
    from_date = request.args.get('from_date', '')
    to_date = request.args.get('to_date', '')

    query = Task.query.filter_by(is_active=True)
    if status:
        query = query.filter(Task.status == status)
    if priority:
        query = query.filter(Task.priority == priority)
    if assignee_id:
        query = query.filter(Task.assigned_to_id == int(assignee_id))
    if from_date:
        query = query.filter(Task.created_at >= datetime.strptime(from_date, '%Y-%m-%d'))
    if to_date:
        query = query.filter(Task.created_at <= datetime.strptime(to_date, '%Y-%m-%d'))

    tasks = query.order_by(Task.created_at.desc()).all()
    return jsonify({'success': True, 'count': len(tasks), 'data': [t.to_dict() for t in tasks]})


@reports_bp.route('/api/summary')
@login_required
def summary():
    """High-level analytics summary."""
    # Task completion rate
    total_tasks = Task.query.filter_by(is_active=True).count()
    completed = Task.query.filter_by(status='Completed', is_active=True).count()
    completion_rate = round((completed / total_tasks * 100) if total_tasks else 0, 1)

    # Avg salary by department
    salary_data = db.session.query(
        Department.name,
        func.avg(Employee.salary).label('avg_salary'),
        func.count(Employee.id).label('count')
    ).join(Employee, Employee.department_id == Department.id)\
     .filter(Employee.is_active == True)\
     .group_by(Department.name).all()

    # Task overdue count by assignee
    today = date.today()
    overdue_by_emp = db.session.query(
        Employee.first_name, Employee.last_name, func.count(Task.id).label('overdue')
    ).join(Task, Task.assigned_to_id == Employee.id)\
     .filter(Task.is_active == True, Task.status.notin_(['Completed', 'Cancelled']), Task.due_date < today)\
     .group_by(Employee.id).order_by(func.count(Task.id).desc()).limit(10).all()

    # Priority breakdown
    priority_data = db.session.query(
        Task.priority, func.count(Task.id)
    ).filter_by(is_active=True).group_by(Task.priority).all()

    # Gender distribution
    gender_data = db.session.query(
        Employee.gender, func.count(Employee.id)
    ).filter_by(is_active=True).group_by(Employee.gender).all()

    return jsonify({
        'completion_rate': completion_rate,
        'total_tasks': total_tasks,
        'completed_tasks': completed,
        'salary_by_dept': [
            {'dept': d, 'avg_salary': round(float(s or 0), 2), 'count': c}
            for d, s, c in salary_data
        ],
        'overdue_by_emp': [
            {'name': f'{fn} {ln}', 'overdue': o}
            for fn, ln, o in overdue_by_emp
        ],
        'priority_breakdown': [{'priority': p, 'count': c} for p, c in priority_data],
        'gender_distribution': [{'gender': g or 'Not Specified', 'count': c} for g, c in gender_data],
    })


@reports_bp.route('/api/export/employees')
@login_required
def export_employees_csv():
    """Export employees to CSV."""
    employees = Employee.query.filter_by(is_active=True).order_by(Employee.first_name).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Emp ID', 'First Name', 'Last Name', 'Email', 'Phone',
                     'Gender', 'Designation', 'Department', 'Salary',
                     'Status', 'Date of Joining', 'City', 'State'])
    for e in employees:
        writer.writerow([
            e.emp_id, e.first_name, e.last_name, e.email, e.phone,
            e.gender, e.designation,
            e.department.name if e.department else '',
            e.salary, e.status,
            e.date_of_joining.strftime('%Y-%m-%d') if e.date_of_joining else '',
            e.city, e.state
        ])
    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = 'attachment; filename=employees_export.csv'
    response.headers['Content-Type'] = 'text/csv'
    return response


@reports_bp.route('/api/export/tasks')
@login_required
def export_tasks_csv():
    """Export tasks to CSV."""
    tasks = Task.query.filter_by(is_active=True).order_by(Task.created_at.desc()).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Task Code', 'Title', 'Assigned To', 'Priority', 'Status',
                     'Category', 'Due Date', 'Completed Date',
                     'Est. Hours', 'Actual Hours', 'Tags'])
    for t in tasks:
        writer.writerow([
            t.task_code, t.title,
            t.assignee.full_name if t.assignee else '',
            t.priority, t.status, t.category,
            t.due_date.strftime('%Y-%m-%d') if t.due_date else '',
            t.completed_date.strftime('%Y-%m-%d') if t.completed_date else '',
            t.estimated_hours, t.actual_hours, t.tags
        ])
    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = 'attachment; filename=tasks_export.csv'
    response.headers['Content-Type'] = 'text/csv'
    return response
