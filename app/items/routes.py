from flask import Blueprint, render_template

bp = Blueprint('items', __name__, template_folder='../templates')

@bp.route('/', endpoint='item_list')
def item_list():
    # 나중에: 검색/필터/페이지네이션 붙일 자리
    return render_template('items/list.html')

@bp.route('/<int:item_id>')
def item_detail(item_id):
    return render_template('items/detail.html', item_id=item_id)
