from flask import Blueprint, render_template

bp = Blueprint('vendor', __name__, template_folder='templates')

@bp.route('/')
def vendor_home():
    # 나중에: 로그인한 vendor의 대시보드로 이동
    return render_template('vendor/home.html')
