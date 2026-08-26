"""
Magnus Application — Database Seeder
Run: python seed.py
Creates demo data: 1 admin user, departments, employees, tasks.
"""
from app import create_app, db
from app.models import User, Department, Employee, Task
from datetime import date, datetime, timedelta
import random

app = create_app('development')

DEPARTMENTS = [
    ('Engineering', 'ENG', 'Alex Johnson', 'Hyderabad'),
    ('Product Management', 'PM', 'Priya Sharma', 'Bangalore'),
    ('Quality Assurance', 'QA', 'Ravi Kumar', 'Hyderabad'),
    ('Human Resources', 'HR', 'Neha Patel', 'Mumbai'),
    ('Finance', 'FIN', 'Suresh Reddy', 'Chennai'),
    ('Data Analytics', 'DA', 'Ananya Singh', 'Pune'),
    ('DevOps', 'OPS', 'Kiran Rao', 'Hyderabad'),
    ('Marketing', 'MKT', 'Meera Nair', 'Delhi'),
]

EMPLOYEES = [
    ('Amit', 'Sharma', 'amit.sharma@magnus.com', '+91 98765 11001', 'Male', 'ENG', 'Senior Software Engineer', 1200000),
    ('Priya', 'Verma', 'priya.verma@magnus.com', '+91 98765 11002', 'Female', 'PM', 'Product Manager', 1500000),
    ('Rahul', 'Gupta', 'rahul.gupta@magnus.com', '+91 98765 11003', 'Male', 'ENG', 'Full Stack Developer', 900000),
    ('Anjali', 'Singh', 'anjali.singh@magnus.com', '+91 98765 11004', 'Female', 'QA', 'QA Lead', 850000),
    ('Vikram', 'Nair', 'vikram.nair@magnus.com', '+91 98765 11005', 'Male', 'ENG', 'Backend Developer', 1100000),
    ('Sneha', 'Patel', 'sneha.patel@magnus.com', '+91 98765 11006', 'Female', 'HR', 'HR Manager', 800000),
    ('Karan', 'Mehta', 'karan.mehta@magnus.com', '+91 98765 11007', 'Male', 'FIN', 'Finance Analyst', 750000),
    ('Deepa', 'Reddy', 'deepa.reddy@magnus.com', '+91 98765 11008', 'Female', 'DA', 'Data Analyst', 1050000),
    ('Suresh', 'Kumar', 'suresh.kumar@magnus.com', '+91 98765 11009', 'Male', 'OPS', 'DevOps Engineer', 1200000),
    ('Meena', 'Iyer', 'meena.iyer@magnus.com', '+91 98765 11010', 'Female', 'MKT', 'Marketing Specialist', 700000),
    ('Arjun', 'Pillai', 'arjun.pillai@magnus.com', '+91 98765 11011', 'Male', 'ENG', 'Software Architect', 1800000),
    ('Pooja', 'Joshi', 'pooja.joshi@magnus.com', '+91 98765 11012', 'Female', 'DA', 'Sr. Data Analyst', 1150000),
    ('Raj', 'Malhotra', 'raj.malhotra@magnus.com', '+91 98765 11013', 'Male', 'QA', 'Automation Engineer', 900000),
    ('Kavitha', 'Menon', 'kavitha.menon@magnus.com', '+91 98765 11014', 'Female', 'PM', 'Business Analyst', 1000000),
    ('Nikhil', 'Shah', 'nikhil.shah@magnus.com', '+91 98765 11015', 'Male', 'ENG', 'Frontend Developer', 850000),
]

TASKS = [
    ('Implement REST API for Employee Module', 'ENG', 'High', 'In Progress', 'Backend', 20, 15),
    ('Set up CI/CD pipeline with GitHub Actions', 'OPS', 'Critical', 'Open', 'DevOps', 40, 0),
    ('Write automated test cases for login module', 'QA', 'High', 'Completed', 'Testing', 16, 18),
    ('Dashboard analytics with Chart.js', 'ENG', 'Medium', 'In Progress', 'Frontend', 24, 10),
    ('Employee onboarding process design', 'HR', 'Medium', 'Open', 'HR', 8, 0),
    ('Q3 Financial report preparation', 'FIN', 'High', 'Review', 'Finance', 30, 28),
    ('Market analysis for new product launch', 'MKT', 'Medium', 'Open', 'Marketing', 20, 0),
    ('Data pipeline for sales analytics', 'DA', 'Critical', 'In Progress', 'Data', 60, 20),
    ('Performance optimization for database queries', 'ENG', 'High', 'Completed', 'Backend', 12, 14),
    ('Security audit and vulnerability assessment', 'OPS', 'Critical', 'Open', 'Security', 40, 0),
    ('User acceptance testing for v2.0', 'QA', 'High', 'In Progress', 'Testing', 32, 15),
    ('Product roadmap for Q4 2024', 'PM', 'High', 'Review', 'Planning', 16, 16),
    ('ML model for employee churn prediction', 'DA', 'High', 'Open', 'ML', 80, 0),
    ('Implement Redis caching layer', 'ENG', 'Medium', 'Open', 'Backend', 16, 0),
    ('Social media campaign planning', 'MKT', 'Low', 'Completed', 'Marketing', 10, 9),
]


def seed():
    with app.app_context():
        print('Dropping and recreating tables...')
        db.drop_all()
        db.create_all()

        # ── Admin user ──
        print('Creating admin user...')
        admin = User(
            username='admin',
            email='training@jalaacademy.com',
            full_name='Admin User',
            role='admin',
            is_active=True,
        )
        admin.set_password('jobprogram')
        db.session.add(admin)
        db.session.flush()

        # ── Departments ──
        print(f'Creating {len(DEPARTMENTS)} departments...')
        dept_map = {}
        for name, code, head, location in DEPARTMENTS:
            d = Department(name=name, code=code, head_of_dept=head, location=location,
                           description=f'{name} department at Magnus.', is_active=True)
            db.session.add(d)
            db.session.flush()
            dept_map[code] = d.id

        # ── Employees ──
        print(f'Creating {len(EMPLOYEES)} employees...')
        emp_dept_map = {}  # code → employee id list
        statuses = ['Active'] * 11 + ['Inactive', 'Active', 'On Leave', 'Active']

        for i, (fn, ln, email, phone, gender, dept_code, designation, salary) in enumerate(EMPLOYEES):
            joining = date.today() - timedelta(days=random.randint(30, 1800))
            dob = date.today() - timedelta(days=random.randint(8000, 14000))
            emp = Employee(
                emp_id=f'EMP-{i+1:04d}',
                first_name=fn, last_name=ln,
                email=email, phone=phone, gender=gender,
                designation=designation,
                department_id=dept_map[dept_code],
                salary=salary,
                date_of_joining=joining,
                date_of_birth=dob,
                city=['Hyderabad', 'Bangalore', 'Mumbai', 'Chennai', 'Delhi', 'Pune'][i % 6],
                state=['Telangana', 'Karnataka', 'Maharashtra', 'Tamil Nadu', 'Delhi', 'Maharashtra'][i % 6],
                status=statuses[i],
                is_active=True,
            )
            db.session.add(emp)
            db.session.flush()
            emp_dept_map.setdefault(dept_code, []).append(emp.id)

        # Get all employee IDs
        all_emp_ids = [e.id for e in Employee.query.all()]

        # ── Tasks ──
        print(f'Creating {len(TASKS)} tasks...')
        for i, (title, dept_code, priority, status, category, est, actual) in enumerate(TASKS):
            assignee_ids = emp_dept_map.get(dept_code, all_emp_ids)
            assignee_id = random.choice(assignee_ids) if assignee_ids else None
            due = date.today() + timedelta(days=random.randint(-10, 45))
            completed_date = None
            if status == 'Completed':
                completed_date = date.today() - timedelta(days=random.randint(1, 15))

            task = Task(
                task_code=f'TASK-{i+1:05d}',
                title=title,
                description=f'Detailed implementation of: {title}. Refer to project docs for full scope.',
                assigned_to_id=assignee_id,
                created_by_id=admin.id,
                priority=priority,
                status=status,
                category=category,
                due_date=due,
                completed_date=completed_date,
                estimated_hours=est,
                actual_hours=actual if actual > 0 else None,
                tags=f'{category.lower()}, {priority.lower()}',
                is_active=True,
            )
            db.session.add(task)

        db.session.commit()
        print('\nDatabase seeded successfully!')
        print('─' * 40)
        print('Login credentials:')
        print('   Email    : training@jalaacademy.com')
        print('   Password : jobprogram')
        print('─' * 40)
        print(f'   Departments : {len(DEPARTMENTS)}')
        print(f'   Employees   : {len(EMPLOYEES)}')
        print(f'   Tasks       : {len(TASKS)}')
        print('─' * 40)


if __name__ == '__main__':
    seed()
