from flask import Blueprint, request, jsonify
from ..models.models import Action, SymptomAction, Symptom
from .. import db
from ..utils.auth import jwt_required

# 创建蓝图
bp = Blueprint('actions', __name__, url_prefix='/api/actions')

@bp.route('', methods=['GET'])
def get_actions():
    """获取所有动作"""
    try:
        # 获取查询参数
        difficulty = request.args.get('difficulty', '')
        
        # 构建查询
        query = Action.query
        if difficulty:
            query = query.filter_by(difficulty=difficulty)
        
        # 执行查询
        actions = query.all()
        
        # 构建响应数据
        action_list = []
        for action in actions:
            action_list.append({
                'action_id': action.action_id,
                'action_name': action.action_name,
                'description': action.description,
                'benefit': action.benefit,
                'difficulty': action.difficulty,
                'teaching_steps': action.teaching_steps,
            })
        
        return jsonify({
            'code': 200,
            'message': '获取动作列表成功',
            'data': {
                'actions': action_list
            }
        }), 200
        
    except Exception as e:
        print(f"获取动作列表失败: {str(e)}")
        return jsonify({'code': 500, 'message': '获取动作列表失败，请稍后重试'}), 500

@bp.route('/<int:action_id>', methods=['GET'])
def get_action_detail(action_id):
    """根据动作ID获取动作详情"""
    try:
        # 查询动作
        action = Action.query.filter_by(action_id=action_id).first()
        
        if not action:
            return jsonify({'code': 404, 'message': '动作不存在'}), 404
        
        # 查询相关症状
        related_symptoms = db.session.query(Symptom)\
            .join(SymptomAction, SymptomAction.symptom_id == Symptom.symptom_id)\
            .filter(SymptomAction.action_id == action_id)\
            .all()
        
        # 构建症状列表
        symptom_list = []
        for symptom in related_symptoms:
            symptom_list.append({
                'symptom_id': symptom.symptom_id,
                'symptom_name': symptom.symptom_name,
                'description': symptom.description
            })
        
        # 构建响应数据
        action_data = {
            'action_id': action.action_id,
            'action_name': action.action_name,
            'description': action.description,
            'benefit': action.benefit,
            'difficulty': action.difficulty,
            'teaching_steps': action.teaching_steps,  # 教学步骤 JSON 字符串
            'related_symptoms': symptom_list
        }
        
        return jsonify({
            'code': 200,
            'message': '获取动作详情成功',
            'data': action_data
        }), 200
        
    except Exception as e:
        print(f"获取动作详情失败: {str(e)}")
        return jsonify({'code': 500, 'message': '获取动作详情失败，请稍后重试'}), 500

@bp.route('/search', methods=['GET'])
def search_actions():
    """根据动作名称搜索动作"""
    try:
        # 获取搜索关键词
        keyword = request.args.get('keyword', '')
        
        if not keyword:
            return jsonify({'code': 400, 'message': '请输入搜索关键词'}), 400
        
        # 搜索动作
        actions = Action.query.filter(Action.action_name.like(f'%{keyword}%')).all()
        
        # 构建响应数据
        action_list = []
        for action in actions:
            action_list.append({
                'action_id': action.action_id,
                'action_name': action.action_name,
                'description': action.description,
                'benefit': action.benefit,
                'difficulty': action.difficulty,
                'teaching_steps': action.teaching_steps,
            })
        
        return jsonify({
            'code': 200,
            'message': '搜索动作成功',
            'data': {
                'actions': action_list,
                'keyword': keyword
            }
        }), 200
        
    except Exception as e:
        print(f"搜索动作失败: {str(e)}")
        return jsonify({'code': 500, 'message': '搜索动作失败，请稍后重试'}), 500

@bp.route('/favorite', methods=['POST'])
@jwt_required()
def add_favorite_action(user_id):
    """添加收藏动作"""
    try:
        data = request.get_json()
        
        # 验证请求数据
        if 'action_id' not in data:
            return jsonify({'code': 400, 'message': '缺少动作ID'}), 400
        
        # 验证动作是否存在
        action = Action.query.filter_by(action_id=data['action_id']).first()
        if not action:
            return jsonify({'code': 404, 'message': '动作不存在'}), 404
        
        # 检查是否已收藏（使用 action_id 判断更准确）
        from ..models.models import FavoriteAction
        existing_favorite = FavoriteAction.query.filter_by(user_id=user_id, action_id=data['action_id']).first()
        if existing_favorite:
            return jsonify({'code': 400, 'message': '该动作已收藏'}), 400
        
        # 创建收藏记录（保存 action_id 以便后续获取详情）
        from datetime import datetime
        favorite_action = FavoriteAction(
            user_id=user_id,
            action_id=action.action_id,
            action_name=action.action_name,
            added_at=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        )
        
        db.session.add(favorite_action)
        db.session.commit()
        
        return jsonify({
            'code': 200,
            'message': '添加收藏动作成功',
            'data': {
                'favorite_id': favorite_action.favorite_id,
                'action_name': favorite_action.action_name,
                'added_at': favorite_action.added_at
            }
        }), 200
        
    except Exception as e:
        print(f"添加收藏动作失败: {str(e)}")
        return jsonify({'code': 500, 'message': '添加收藏动作失败，请稍后重试'}), 500

@bp.route('/favorite', methods=['GET'])
@jwt_required()
def get_favorite_actions(user_id):
    """获取用户的收藏动作"""
    try:
        from ..models.models import FavoriteAction
        
        # 查询收藏动作
        favorite_actions = FavoriteAction.query.filter_by(user_id=user_id).order_by(FavoriteAction.added_at.desc()).all()
        
        # 构建响应数据
        favorite_list = []
        for favorite in favorite_actions:
            favorite_list.append({
                'favorite_id': favorite.favorite_id,
                'action_id': favorite.action_id,
                'action_name': favorite.action_name,
                'added_at': favorite.added_at
            })
        
        return jsonify({
            'code': 200,
            'message': '获取收藏动作成功',
            'data': {
                'favorites': favorite_list
            }
        }), 200
        
    except Exception as e:
        print(f"获取收藏动作失败: {str(e)}")
        return jsonify({'code': 500, 'message': '获取收藏动作失败，请稍后重试'}), 500

@bp.route('/favorite/<int:favorite_id>', methods=['DELETE'])
@jwt_required()
def delete_favorite_action(user_id, favorite_id):
    """删除收藏动作"""
    try:
        from ..models.models import FavoriteAction
        
        # 查询收藏动作
        favorite_action = FavoriteAction.query.filter_by(favorite_id=favorite_id, user_id=user_id).first()
        
        if not favorite_action:
            return jsonify({'code': 404, 'message': '收藏动作不存在'}), 404
        
        # 删除收藏动作
        db.session.delete(favorite_action)
        db.session.commit()
        
        return jsonify({
            'code': 200,
            'message': '删除收藏动作成功'
        }), 200
        
    except Exception as e:
        print(f"删除收藏动作失败: {str(e)}")
        return jsonify({'code': 500, 'message': '删除收藏动作失败，请稍后重试'}), 500