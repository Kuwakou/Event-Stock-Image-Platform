from flask import Blueprint, request, redirect, url_for, flash

bp = Blueprint('auth', __name__, template_folder='../templates')

@bp.post('/login', endpoint='login_post')
def login_post():
    email = request.form.get('email')
    password = request.form.get('password')
    # TODO: 실제 로그인 검증 로직
    flash(f"로그인 시도: {email}", "info")
    return redirect(url_for('index'))

@bp.post('/register', endpoint='register_post')
def register_post():
    email = request.form.get('email')
    password = request.form.get('password')
    role = request.form.get('role', 'customer')
    # TODO: 실제 회원가입 처리 로직
    flash(f"회원가입 시도: {email}", "info")
    return redirect(url_for('index'))
