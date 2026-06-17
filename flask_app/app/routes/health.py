from flask import Blueprint, request, jsonify
from ..models.models import HealthRecord
from .. import db
from ..utils.auth import jwt_required
from datetime import datetime
import random

# 创建蓝图
bp = Blueprint('health', __name__, url_prefix='/api/health')

@bp.route('/records', methods=['GET'])
@jwt_required()
def get_health_records(user_id):
    """获取用户的健康记录"""
    try:
        # 获取查询参数
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # 查询健康记录，按分析时间倒序排列
        records = HealthRecord.query.filter_by(user_id=user_id)\
            .order_by(HealthRecord.analysis_time.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        # 构建响应数据
        record_list = []
        for record in records.items:
            record_list.append({
                'record_id': record.record_id,
                'analysis_time': record.analysis_time,
                'overall_score': record.overall_score,
                'spine_score': record.spine_score,
                'joint_score': record.joint_score,
                'alignment_score': record.alignment_score,
                'balance_score': record.balance_score,
                'symptoms': record.symptoms,
                'recommendations': record.recommendations
            })
        
        return jsonify({
            'code': 200,
            'message': '获取健康记录成功',
            'data': {
                'records': record_list,
                'total': records.total,
                'page': page,
                'per_page': per_page,
                'pages': records.pages
            }
        }), 200
        
    except Exception as e:
        print(f"获取健康记录失败: {str(e)}")
        return jsonify({'code': 500, 'message': '获取健康记录失败，请稍后重试'}), 500

@bp.route('/records', methods=['POST'])
@jwt_required()
def create_health_record(user_id):
    """创建健康记录"""
    try:
        data = request.get_json()
        
        # 验证请求数据
        required_fields = ['overall_score', 'spine_score', 'joint_score', 'alignment_score', 'balance_score']
        for field in required_fields:
            if field not in data:
                return jsonify({'code': 400, 'message': f'缺少{field}字段'}), 400
        
        # 创建健康记录
        new_record = HealthRecord(
            user_id=user_id,
            analysis_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            overall_score=data['overall_score'],
            spine_score=data['spine_score'],
            joint_score=data['joint_score'],
            alignment_score=data['alignment_score'],
            balance_score=data['balance_score'],
            symptoms=data.get('symptoms', ''),
            recommendations=data.get('recommendations', '')
        )
        
        db.session.add(new_record)
        db.session.commit()
        
        return jsonify({
            'code': 200,
            'message': '创建健康记录成功',
            'data': {
                'record_id': new_record.record_id,
                'analysis_time': new_record.analysis_time,
                'overall_score': new_record.overall_score,
                'spine_score': new_record.spine_score,
                'joint_score': new_record.joint_score,
                'alignment_score': new_record.alignment_score,
                'balance_score': new_record.balance_score,
                'symptoms': new_record.symptoms,
                'recommendations': new_record.recommendations
            }
        }), 200
        
    except Exception as e:
        print(f"创建健康记录失败: {str(e)}")
        return jsonify({'code': 500, 'message': '创建健康记录失败，请稍后重试'}), 500

@bp.route('/records/<int:record_id>', methods=['GET'])
@jwt_required()
def get_health_record(user_id, record_id):
    """获取单个健康记录详情"""
    try:
        # 查询健康记录
        record = HealthRecord.query.filter_by(record_id=record_id, user_id=user_id).first()
        
        if not record:
            return jsonify({'code': 404, 'message': '健康记录不存在'}), 404
        
        # 构建响应数据
        record_data = {
            'record_id': record.record_id,
            'analysis_time': record.analysis_time,
            'overall_score': record.overall_score,
            'spine_score': record.spine_score,
            'joint_score': record.joint_score,
            'alignment_score': record.alignment_score,
            'balance_score': record.balance_score,
            'symptoms': record.symptoms,
            'recommendations': record.recommendations
        }
        
        return jsonify({
            'code': 200,
            'message': '获取健康记录详情成功',
            'data': record_data
        }), 200
        
    except Exception as e:
        print(f"获取健康记录详情失败: {str(e)}")
        return jsonify({'code': 500, 'message': '获取健康记录详情失败，请稍后重试'}), 500

@bp.route('/records/<int:record_id>', methods=['PUT'])
@jwt_required()
def update_health_record(user_id, record_id):
    """更新健康记录"""
    try:
        data = request.get_json()
        
        # 查询健康记录
        record = HealthRecord.query.filter_by(record_id=record_id, user_id=user_id).first()
        
        if not record:
            return jsonify({'code': 404, 'message': '健康记录不存在'}), 404
        
        # 更新健康记录
        if 'overall_score' in data:
            record.overall_score = data['overall_score']
        if 'spine_score' in data:
            record.spine_score = data['spine_score']
        if 'joint_score' in data:
            record.joint_score = data['joint_score']
        if 'alignment_score' in data:
            record.alignment_score = data['alignment_score']
        if 'balance_score' in data:
            record.balance_score = data['balance_score']
        if 'symptoms' in data:
            record.symptoms = data['symptoms']
        if 'recommendations' in data:
            record.recommendations = data['recommendations']
        
        db.session.commit()
        
        # 构建响应数据
        record_data = {
            'record_id': record.record_id,
            'analysis_time': record.analysis_time,
            'overall_score': record.overall_score,
            'spine_score': record.spine_score,
            'joint_score': record.joint_score,
            'alignment_score': record.alignment_score,
            'balance_score': record.balance_score,
            'symptoms': record.symptoms,
            'recommendations': record.recommendations
        }
        
        return jsonify({
            'code': 200,
            'message': '更新健康记录成功',
            'data': record_data
        }), 200
        
    except Exception as e:
        print(f"更新健康记录失败: {str(e)}")
        return jsonify({'code': 500, 'message': '更新健康记录失败，请稍后重试'}), 500

@bp.route('/records/<int:record_id>', methods=['DELETE'])
@jwt_required()
def delete_health_record(user_id, record_id):
    """删除健康记录"""
    try:
        # 查询健康记录
        record = HealthRecord.query.filter_by(record_id=record_id, user_id=user_id).first()
        
        if not record:
            return jsonify({'code': 404, 'message': '健康记录不存在'}), 404
        
        # 删除健康记录
        db.session.delete(record)
        db.session.commit()
        
        return jsonify({
            'code': 200,
            'message': '删除健康记录成功'
        }), 200
        
    except Exception as e:
        print(f"删除健康记录失败: {str(e)}")
        return jsonify({'code': 500, 'message': '删除健康记录失败，请稍后重试'}), 500

@bp.route('/records/latest', methods=['GET'])
@jwt_required()
def get_latest_health_record(user_id):
    """获取用户最新的健康记录"""
    try:
        # 查询最新的健康记录
        record = HealthRecord.query.filter_by(user_id=user_id)\
            .order_by(HealthRecord.analysis_time.desc())\
            .first()
        
        if not record:
            return jsonify({'code': 404, 'message': '暂无健康记录'}), 404
        
        # 构建响应数据
        record_data = {
            'record_id': record.record_id,
            'analysis_time': record.analysis_time,
            'overall_score': record.overall_score,
            'spine_score': record.spine_score,
            'joint_score': record.joint_score,
            'alignment_score': record.alignment_score,
            'balance_score': record.balance_score,
            'symptoms': record.symptoms,
            'recommendations': record.recommendations
        }
        
        return jsonify({
            'code': 200,
            'message': '获取最新健康记录成功',
            'data': record_data
        }), 200
        
    except Exception as e:
        print(f"获取最新健康记录失败: {str(e)}")
        return jsonify({'code': 500, 'message': '获取最新健康记录失败，请稍后重试'}), 500

@bp.route('/posture/analyze', methods=['POST'])
@jwt_required()
def analyze_posture_api(user_id):
    """体态分析API"""
    try:
        # 模拟体态分析结果
        # 生成随机评分（70-100之间）
        spinal_score = round(random.uniform(70, 100), 1)
        joint_score = round(random.uniform(70, 100), 1)
        alignment_score = round(random.uniform(70, 100), 1)
        balance_score = round(random.uniform(70, 100), 1)
        
        # 计算综合评分（加权平均）
        overall_score = round((spinal_score * 0.3 + joint_score * 0.25 + alignment_score * 0.25 + balance_score * 0.2), 1)
        
        # 确定健康等级
        if overall_score >= 80:
            health_level = "健康"
        elif overall_score >= 70:
            health_level = "轻度异常"
        elif overall_score >= 60:
            health_level = "中度异常"
        else:
            health_level = "重度异常"
        
        # 模拟症状
        symptoms_list = ["轻度脊柱侧弯", "肩部不平衡", "骨盆前倾", "膝关节力线异常", "平衡能力下降"]
        random.shuffle(symptoms_list)
        selected_symptoms = symptoms_list[:random.randint(0, 2)]
        symptoms_text = ", ".join(selected_symptoms) if selected_symptoms else "无明显症状"
        
        # 模拟太极动作建议
        taiji_movements = ["云手", "单鞭", "揽雀尾", "站桩调正", "白鹤亮翅", "野马分鬃", "马步桩", "弓步", "金鸡独立"]
        random.shuffle(taiji_movements)
        selected_movements = taiji_movements[:random.randint(3, 5)]
        recommendations_text = f"建议练习: {', '.join(selected_movements)}"
        
        # 构建详细症状和建议数据
        detailed_symptoms = [{'name': symptom, 'severity': '轻度'} for symptom in selected_symptoms]
        detailed_recommendations = [{'symptom': '体态改善', 'movements': selected_movements}]
        
        # 构建响应数据
        analysis_result = {
            'overall_score': overall_score,
            'spine_score': spinal_score,
            'joint_score': joint_score,
            'alignment_score': alignment_score,
            'balance_score': balance_score,
            'health_level': health_level,
            'symptoms': symptoms_text,
            'recommendations': recommendations_text,
            'detailed_symptoms': detailed_symptoms,
            'detailed_recommendations': detailed_recommendations
        }
        
        return jsonify({
            'code': 200,
            'message': '体态分析成功',
            'data': analysis_result
        }), 200
        
    except Exception as e:
        print(f"体态分析失败: {str(e)}")
        return jsonify({'code': 500, 'message': '体态分析失败，请稍后重试'}), 500