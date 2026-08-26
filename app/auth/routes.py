from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app.auth import auth_bp
from app.models import User
from app import db
from datetime import datetime


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        username = data.get('username', '').strip()
        password = data.get('password', '').strip()
        remember = data.get('remember', False)

        if not username or not password:
            msg = 'Please enter username/email and password.'
            if request.is_json:
                return jsonify({'success': False, 'message': msg}), 400
            flash(msg, 'danger')
            return render_template('auth/login.html', title='Login')

        # Allow login by username or email
        user = User.query.filter(
            (User.username == username) | (User.email == username)
        ).first()

        if user and user.is_active and user.check_password(password):
            login_user(user, remember=bool(remember))
            user.last_login = datetime.utcnow()
            db.session.commit()

            if request.is_json:
                return jsonify({'success': True, 'redirect': url_for('main.dashboard')})

            next_page = request.args.get('next')
            return redirect(next_page or url_for('main.dashboard'))
        else:
            msg = 'Invalid credentials. Please check your username/email and password.'
            if request.is_json:
                return jsonify({'success': False, 'message': msg}), 401
            flash(msg, 'danger')

    return render_template('auth/login.html', title='Login')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/profile')
@login_required
def profile():
    return render_template('auth/profile.html', title='My Profile')


@auth_bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    data = request.get_json()
    current_pw = data.get('current_password', '')
    new_pw = data.get('new_password', '')
    confirm_pw = data.get('confirm_password', '')

    if not current_user.check_password(current_pw):
        return jsonify({'success': False, 'message': 'Current password is incorrect.'}), 400

    if new_pw != confirm_pw:
        return jsonify({'success': False, 'message': 'New passwords do not match.'}), 400

    if len(new_pw) < 6:
        return jsonify({'success': False, 'message': 'Password must be at least 6 characters.'}), 400

    current_user.set_password(new_pw)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Password changed successfully.'})
