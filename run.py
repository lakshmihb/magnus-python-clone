"""
Magnus Application Entry Point
Run: python run.py
"""
from app import create_app, db
import os

app = create_app(os.environ.get('FLASK_ENV', 'development'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    print('\nMagnus is running!')
    print('   URL: http://127.0.0.1:5000')
    print('   Login: training@jalaacademy.com / jobprogram')
    print('   (Run seed.py first if this is a fresh start)\n')
    app.run(host='0.0.0.0', port=5000, debug=True)
