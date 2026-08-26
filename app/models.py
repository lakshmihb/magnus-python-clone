from datetime import datetime
from flask_login import UserMixin
from app import db, login_manager
import bcrypt


# ─────────────────────────────────────────────
# User Model (Authentication)
# ─────────────────────────────────────────────
class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120))
    role = db.Column(db.String(20), default='user')  # admin, user
    is_active = db.Column(db.Boolean, default=True)
    last_login = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = bcrypt.hashpw(
            password.encode('utf-8'), bcrypt.gensalt()
        ).decode('utf-8')

    def check_password(self, password):
        return bcrypt.checkpw(
            password.encode('utf-8'),
            self.password_hash.encode('utf-8')
        )

    def __repr__(self):
        return f'<User {self.username}>'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ─────────────────────────────────────────────
# Department Model
# ─────────────────────────────────────────────
class Department(db.Model):
    __tablename__ = 'departments'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    code = db.Column(db.String(10), unique=True, nullable=False)
    description = db.Column(db.Text)
    head_of_dept = db.Column(db.String(100))
    location = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    employees = db.relationship('Employee', backref='department', lazy='dynamic')

    @property
    def employee_count(self):
        return self.employees.filter_by(is_active=True).count()

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'description': self.description,
            'head_of_dept': self.head_of_dept,
            'location': self.location,
            'is_active': self.is_active,
            'employee_count': self.employee_count,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else None,
        }

    def __repr__(self):
        return f'<Department {self.name}>'


# ─────────────────────────────────────────────
# Employee Model
# ─────────────────────────────────────────────
class Employee(db.Model):
    __tablename__ = 'employees'

    id = db.Column(db.Integer, primary_key=True)
    emp_id = db.Column(db.String(20), unique=True, nullable=False)
    first_name = db.Column(db.String(60), nullable=False)
    last_name = db.Column(db.String(60), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    gender = db.Column(db.String(10))
    date_of_birth = db.Column(db.Date)
    date_of_joining = db.Column(db.Date)
    designation = db.Column(db.String(100))
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'))
    salary = db.Column(db.Float, default=0.0)
    address = db.Column(db.Text)
    city = db.Column(db.String(60))
    state = db.Column(db.String(60))
    status = db.Column(db.String(20), default='Active')   # Active, Inactive, On Leave
    profile_notes = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    tasks = db.relationship('Task', backref='assignee', lazy='dynamic',
                            foreign_keys='Task.assigned_to_id')

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'

    @property
    def active_tasks(self):
        return self.tasks.filter(Task.status != 'Completed').count()

    def to_dict(self):
        return {
            'id': self.id,
            'emp_id': self.emp_id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': self.full_name,
            'email': self.email,
            'phone': self.phone,
            'gender': self.gender,
            'designation': self.designation,
            'department_id': self.department_id,
            'department': self.department.name if self.department else None,
            'salary': self.salary,
            'date_of_joining': self.date_of_joining.strftime('%Y-%m-%d') if self.date_of_joining else None,
            'date_of_birth': self.date_of_birth.strftime('%Y-%m-%d') if self.date_of_birth else None,
            'city': self.city,
            'state': self.state,
            'address': self.address,
            'status': self.status,
            'is_active': self.is_active,
            'active_tasks': self.active_tasks,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else None,
        }

    def __repr__(self):
        return f'<Employee {self.emp_id} - {self.full_name}>'


# ─────────────────────────────────────────────
# Task Model
# ─────────────────────────────────────────────
class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    task_code = db.Column(db.String(20), unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    assigned_to_id = db.Column(db.Integer, db.ForeignKey('employees.id'))
    created_by_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    priority = db.Column(db.String(20), default='Medium')   # Low, Medium, High, Critical
    status = db.Column(db.String(30), default='Open')       # Open, In Progress, Review, Completed, Cancelled
    category = db.Column(db.String(60))
    due_date = db.Column(db.Date)
    completed_date = db.Column(db.Date)
    estimated_hours = db.Column(db.Float)
    actual_hours = db.Column(db.Float)
    tags = db.Column(db.String(200))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship
    created_by = db.relationship('User', foreign_keys=[created_by_id])

    @property
    def is_overdue(self):
        if self.due_date and self.status not in ('Completed', 'Cancelled'):
            from datetime import date
            return self.due_date < date.today()
        return False

    def to_dict(self):
        return {
            'id': self.id,
            'task_code': self.task_code,
            'title': self.title,
            'description': self.description,
            'assigned_to_id': self.assigned_to_id,
            'assigned_to': self.assignee.full_name if self.assignee else 'Unassigned',
            'priority': self.priority,
            'status': self.status,
            'category': self.category,
            'due_date': self.due_date.strftime('%Y-%m-%d') if self.due_date else None,
            'completed_date': self.completed_date.strftime('%Y-%m-%d') if self.completed_date else None,
            'estimated_hours': self.estimated_hours,
            'actual_hours': self.actual_hours,
            'tags': self.tags,
            'is_overdue': self.is_overdue,
            'is_active': self.is_active,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else None,
        }

    def __repr__(self):
        return f'<Task {self.task_code} - {self.title}>'
