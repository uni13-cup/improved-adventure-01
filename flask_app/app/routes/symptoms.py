from flask import Blueprint, request, jsonify
from ..models.models import Symptom, SymptomAction, Action
from .. import db
from ..utils.auth import jwt_required

# 创建蓝图
bp = Blueprint('symptoms', __name__, url_prefix='/api/symptoms')

@bp.route('', methods=['GET'])
def get_symptoms():
    """获取所有症状"""
    try:
        # 查询所有症状
        symptoms = Symptom.query.all()
        
        # 构建响应数据
        symptom_list = []
        for symptom in symptoms:
            symptom_list.append({
                'symptom_id': symptom.symptom_id,
                'symptom_name': symptom.symptom_name,
                'description': symptom.description
            })
        
        return jsonify({
            'code': 200,
            'message': '获取症状列表成功',
            'data': {
                'symptoms': symptom_list
            }
        }), 200
        
    except Exception as e:
        print(f"获取症状列表失败: {str(e)}")
        return jsonify({'code': 500, 'message': '获取症状列表失败，请稍后重试'}), 500

@bp.route('/<int:symptom_id>', methods=['GET'])
def get_symptom_detail(symptom_id):
    """根据症状ID获取症状详情"""
    try:
        # 查询症状
        symptom = Symptom.query.filter_by(symptom_id=symptom_id).first()
        
        if not symptom:
            return jsonify({'code': 404, 'message': '症状不存在'}), 404
        
        # 查询相关动作
        related_actions = db.session.query(Action)\
            .join(SymptomAction, SymptomAction.action_id == Action.action_id)\
            .filter(SymptomAction.symptom_id == symptom_id)\
            .all()
        
        # 构建动作列表
        action_list = []
        for action in related_actions:
            action_list.append({
                'action_id': action.action_id,
                'action_name': action.action_name,
                'description': action.description,
                'benefit': action.benefit,
                'difficulty': action.difficulty
            })
        
        # 构建响应数据
        symptom_data = {
            'symptom_id': symptom.symptom_id,
            'symptom_name': symptom.symptom_name,
            'description': symptom.description,
            'related_actions': action_list
        }
        
        return jsonify({
            'code': 200,
            'message': '获取症状详情成功',
            'data': symptom_data
        }), 200
        
    except Exception as e:
        print(f"获取症状详情失败: {str(e)}")
        return jsonify({'code': 500, 'message': '获取症状详情失败，请稍后重试'}), 500

@bp.route('/search', methods=['GET'])
def search_symptoms():
    """根据症状名称搜索症状"""
    try:
        # 获取搜索关键词
        keyword = request.args.get('keyword', '')
        
        if not keyword:
            return jsonify({'code': 400, 'message': '请输入搜索关键词'}), 400
        
        # 搜索症状
        symptoms = Symptom.query.filter(Symptom.symptom_name.like(f'%{keyword}%')).all()
        
        # 构建响应数据
        symptom_list = []
        for symptom in symptoms:
            symptom_list.append({
                'symptom_id': symptom.symptom_id,
                'symptom_name': symptom.symptom_name,
                'description': symptom.description
            })
        
        return jsonify({
            'code': 200,
            'message': '搜索症状成功',
            'data': {
                'symptoms': symptom_list,
                'keyword': keyword
            }
        }), 200
        
    except Exception as e:
        print(f"搜索症状失败: {str(e)}")
        return jsonify({'code': 500, 'message': '搜索症状失败，请稍后重试'}), 500