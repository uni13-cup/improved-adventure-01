from flask import Blueprint, request, jsonify
from ..models.models import User, HealthRecord, GAD7Assessment, FavoriteAction
from .. import db
from ..utils.auth import jwt_required
from datetime import datetime
import json

# 创建蓝图
bp = Blueprint('user', __name__, url_prefix='/api/user')

@bp.route('/profile', methods=['GET'])
@jwt_required()
def get_user_profile(user_id):
    """获取用户个人资料"""
    try:
        # 查询用户
        user = User.query.filter_by(user_id=user_id).first()
        
        if not user:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404
        
        # 构建响应数据
        user_data = {
            'user_id': user.user_id,
            'username': user.username,
            'email': user.email,
            'created_at': user.created_at,
            'last_login': user.last_login
        }
        
        return jsonify({
            'code': 200,
            'message': '获取个人资料成功',
            'data': user_data
        }), 200
        
    except Exception as e:
        print(f"获取个人资料失败: {str(e)}")
        return jsonify({'code': 500, 'message': '获取个人资料失败，请稍后重试'}), 500

@bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_user_profile(user_id):
    """更新用户个人资料"""
    try:
        data = request.get_json()
        
        # 查询用户
        user = User.query.filter_by(user_id=user_id).first()
        
        if not user:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404
        
        # 更新用户资料
        if 'email' in data:
            # 检查邮箱是否已被其他用户使用
            existing_user = User.query.filter_by(email=data['email']).first()
            if existing_user and existing_user.user_id != user_id:
                return jsonify({'code': 400, 'message': '邮箱已被其他用户使用'}), 400
            user.email = data['email']
        
        if 'password' in data:
            # 哈希密码
            from passlib.hash import pbkdf2_sha256
            user.password_hash = pbkdf2_sha256.hash(data['password'])
        
        db.session.commit()
        
        # 构建响应数据
        user_data = {
            'user_id': user.user_id,
            'username': user.username,
            'email': user.email,
            'created_at': user.created_at,
            'last_login': user.last_login
        }
        
        return jsonify({
            'code': 200,
            'message': '更新个人资料成功',
            'data': user_data
        }), 200
        
    except Exception as e:
        print(f"更新个人资料失败: {str(e)}")
        return jsonify({'code': 500, 'message': '更新个人资料失败，请稍后重试'}), 500

@bp.route('/statistics', methods=['GET'])
@jwt_required()
def get_user_statistics(user_id):
    """获取用户统计数据"""
    try:
        # 获取健康记录统计
        health_records = HealthRecord.query.filter_by(user_id=user_id).order_by(HealthRecord.analysis_time.desc()).all()
        
        health_stats = {
            'total_records': len(health_records),
            'latest_score': health_records[0].overall_score if health_records else 0,
            'average_score': sum(record.overall_score for record in health_records) / len(health_records) if health_records else 0,
            'highest_score': max(record.overall_score for record in health_records) if health_records else 0,
            'lowest_score': min(record.overall_score for record in health_records) if health_records else 0
        }
        
        # 获取心理健康测评统计
        mental_assessments = GAD7Assessment.query.filter_by(user_id=user_id).order_by(GAD7Assessment.assessment_date.desc()).all()
        
        mental_stats = {
            'total_assessments': len(mental_assessments),
            'latest_score': mental_assessments[0].total_score if mental_assessments else 0,
            'latest_severity': mental_assessments[0].severity_level if mental_assessments else "无测评记录"
        }
        
        # 获取收藏动作统计
        favorite_actions = FavoriteAction.query.filter_by(user_id=user_id).all()
        
        favorite_stats = {
            'total_favorites': len(favorite_actions)
        }
        
        # 构建响应数据
        statistics_data = {
            'health': health_stats,
            'mental': mental_stats,
            'favorites': favorite_stats
        }
        
        return jsonify({
            'code': 200,
            'message': '获取统计数据成功',
            'data': statistics_data
        }), 200
        
    except Exception as e:
        print(f"获取统计数据失败: {str(e)}")
        return jsonify({'code': 500, 'message': '获取统计数据失败，请稍后重试'}), 500

@bp.route('/favorites', methods=['GET'])
@jwt_required()
def get_user_favorites(user_id):
    """获取用户的收藏动作"""
    try:
        # 查询收藏动作
        favorite_actions = FavoriteAction.query.filter_by(user_id=user_id).order_by(FavoriteAction.added_at.desc()).all()
        
        # 构建响应数据
        favorite_list = []
        for favorite in favorite_actions:
            favorite_list.append({
                'favorite_id': favorite.favorite_id,
                'action_name': favorite.action_name,
                'added_at': favorite.added_at
            })
        
        return jsonify({
            'code': 200,
            'message': '获取收藏动作成功',
            'data': {
                'favorites': favorite_list,
                'total': len(favorite_list)
            }
        }), 200
        
    except Exception as e:
        print(f"获取收藏动作失败: {str(e)}")
        return jsonify({'code': 500, 'message': '获取收藏动作失败，请稍后重试'}), 500

@bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_user_dashboard(user_id):
    """获取用户仪表盘数据"""
    try:
        # 获取最新健康记录
        latest_health = HealthRecord.query.filter_by(user_id=user_id).order_by(HealthRecord.analysis_time.desc()).first()
        
        # 获取最新心理健康测评
        latest_mental = GAD7Assessment.query.filter_by(user_id=user_id).order_by(GAD7Assessment.assessment_date.desc()).first()
        
        # 获取收藏动作数量
        favorite_count = FavoriteAction.query.filter_by(user_id=user_id).count()
        
        # 构建响应数据
        dashboard_data = {
            'latest_health': {
                'overall_score': latest_health.overall_score if latest_health else 0,
                'analysis_time': latest_health.analysis_time if latest_health else None,
                'symptoms': latest_health.symptoms if latest_health else "",
                'recommendations': latest_health.recommendations if latest_health else ""
            } if latest_health else None,
            'latest_mental': {
                'total_score': latest_mental.total_score if latest_mental else 0,
                'assessment_date': latest_mental.assessment_date if latest_mental else None,
                'severity_level': latest_mental.severity_level if latest_mental else "无测评记录"
            } if latest_mental else None,
            'favorite_count': favorite_count
        }
        
        return jsonify({
            'code': 200,
            'message': '获取仪表盘数据成功',
            'data': dashboard_data
        }), 200
        
    except Exception as e:
        print(f"获取仪表盘数据失败: {str(e)}")
        return jsonify({'code': 500, 'message': '获取仪表盘数据失败，请稍后重试'}), 500