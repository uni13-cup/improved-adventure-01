from flask import Blueprint, request, jsonify
from ..models.models import GAD7Assessment
from .. import db
from ..utils.auth import jwt_required
from datetime import datetime
import json

# 创建蓝图
bp = Blueprint('mental', __name__, url_prefix='/api/mental')

def calculate_scl90_severity_level(score):
    """根据SCL-90得分计算严重程度"""
    if score < 160:
        return "正常范围"
    elif score < 200:
        return "轻度症状"
    elif score < 250:
        return "中度症状"
    else:
        return "重度症状"

@bp.route('/test', methods=['POST'])
@jwt_required()
def submit_mental_test(user_id):
    """提交心理健康测评（SCL-90）"""
    try:
        data = request.get_json()
        
        # 验证请求数据
        if 'answers' not in data:
            return jsonify({'code': 400, 'message': '缺少测评答案'}), 400
        
        # 验证答案格式
        answers = data['answers']
        if not isinstance(answers, list) or len(answers) != 90:
            return jsonify({'code': 400, 'message': '答案格式错误，需要90个问题的答案'}), 400
        
        # 验证答案值
        for answer in answers:
            if not isinstance(answer, int) or answer < 1 or answer > 5:
                return jsonify({'code': 400, 'message': '答案值错误，每个问题的答案应为1-5之间的整数'}), 400
        
        # 计算总分
        total_score = sum(answers)
        
        # 计算严重程度
        severity_level = calculate_scl90_severity_level(total_score)
        
        # 创建测评记录
        assessment = GAD7Assessment(
            user_id=user_id,
            assessment_date=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            total_score=total_score,
            severity_level=severity_level,
            answers=json.dumps(answers)
        )
        
        db.session.add(assessment)
        db.session.commit()
        
        # 构建响应数据
        response_data = {
            'assessment_id': assessment.assessment_id,
            'assessment_date': assessment.assessment_date,
            'total_score': assessment.total_score,
            'severity_level': assessment.severity_level,
            'answers': answers,
            'recommendation': get_recommendation(severity_level)
        }
        
        return jsonify({
            'code': 200,
            'message': '提交测评成功',
            'data': response_data
        }), 200
        
    except Exception as e:
        print(f"提交测评失败: {str(e)}")
        return jsonify({'code': 500, 'message': '提交测评失败，请稍后重试'}), 500

def get_recommendation(severity_level):
    """根据严重程度返回建议"""
    recommendations = {
        "正常范围": "您的心理健康状况良好，建议保持良好的生活习惯，定期进行心理健康自查，继续维持积极的心态。",
        "轻度症状": "您有轻度心理症状，建议尝试放松训练，如深呼吸、冥想、太极等，保持规律作息，多参加社交活动，必要时寻求专业帮助。",
        "中度症状": "您有中度心理症状，建议寻求心理咨询师的帮助，学习情绪管理技巧，同时可以尝试太极等放松运动，保持良好的生活作息。",
        "重度症状": "您有重度心理症状，建议尽快寻求专业心理健康服务，如心理咨询或心理治疗，必要时考虑药物治疗，同时寻求家人和朋友的支持。"
    }
    return recommendations.get(severity_level, "建议保持良好的心理健康习惯，定期进行心理健康测评。")

@bp.route('/tests', methods=['GET'])
@jwt_required()
def get_mental_tests(user_id):
    """获取用户的测评历史"""
    try:
        # 获取查询参数
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # 查询测评记录，按测评日期倒序排列
        assessments = GAD7Assessment.query.filter_by(user_id=user_id)\
            .order_by(GAD7Assessment.assessment_date.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        # 构建响应数据
        assessment_list = []
        for assessment in assessments.items:
            assessment_list.append({
                'assessment_id': assessment.assessment_id,
                'assessment_date': assessment.assessment_date,
                'total_score': assessment.total_score,
                'severity_level': assessment.severity_level,
                'answers': json.loads(assessment.answers) if assessment.answers else []
            })
        
        return jsonify({
            'code': 200,
            'message': '获取测评历史成功',
            'data': {
                'assessments': assessment_list,
                'total': assessments.total,
                'page': page,
                'per_page': per_page,
                'pages': assessments.pages
            }
        }), 200
        
    except Exception as e:
        print(f"获取测评历史失败: {str(e)}")
        return jsonify({'code': 500, 'message': '获取测评历史失败，请稍后重试'}), 500

@bp.route('/tests/latest', methods=['GET'])
@jwt_required()
def get_latest_mental_test(user_id):
    """获取用户最新的测评结果"""
    try:
        # 查询最新的测评记录
        assessment = GAD7Assessment.query.filter_by(user_id=user_id)\
            .order_by(GAD7Assessment.assessment_date.desc())\
            .first()
        
        if not assessment:
            return jsonify({'code': 404, 'message': '暂无测评记录'}), 404
        
        # 构建响应数据
        assessment_data = {
            'assessment_id': assessment.assessment_id,
            'assessment_date': assessment.assessment_date,
            'total_score': assessment.total_score,
            'severity_level': assessment.severity_level,
            'answers': json.loads(assessment.answers) if assessment.answers else [],
            'recommendation': get_recommendation(assessment.severity_level)
        }
        
        return jsonify({
            'code': 200,
            'message': '获取最新测评结果成功',
            'data': assessment_data
        }), 200
        
    except Exception as e:
        print(f"获取最新测评结果失败: {str(e)}")
        return jsonify({'code': 500, 'message': '获取最新测评结果失败，请稍后重试'}), 500

@bp.route('/questions', methods=['GET'])
def get_scl90_questions():
    """获取SCL-90测评问卷的问题"""
    try:
        questions = [
            "头痛",
            "神经过敏，心中不踏实",
            "头脑中有不必要的想法或字句盘旋",
            "头昏或昏倒",
            "对异性的兴趣减退",
            "对旁人责备求全",
            "感到别人能控制您的思想",
            "责怪别人制造麻烦",
            "忘记性大",
            "担心自己的衣饰整齐及仪态的端正",
            "容易烦恼和激动",
            "胸痛",
            "害怕空旷的场所或街道",
            "感到自己的精力下降，活动减慢",
            "想结束自己的生命",
            "听到旁人听不到的声音",
            "发抖",
            "感到大多数人都不可信任",
            "胃口不好",
            "容易哭泣",
            "同异性相处时感到害羞不自在",
            "感到受骗，中了圈套或有人想抓您",
            "无缘无故地突然感到害怕",
            "自己不能控制地大发脾气",
            "怕单独出门",
            "经常责怪自己",
            "腰痛",
            "感到难以完成任务",
            "感到孤独",
            "感到苦闷",
            "过分担忧",
            "对事物不感兴趣",
            "感到害怕",
            "我的感情容易受到伤害",
            "旁人能知道您的私下想法",
            "感到别人不理解您不同情您",
            "感到人们对您不友好，不喜欢您",
            "做事必须做得很慢以保证做得正确",
            "心跳得很厉害",
            "恶心或胃部不舒服",
            "感到比不上他人",
            "肌肉酸痛",
            "感到有人在监视您谈论您",
            "难以入睡",
            "做事必须反复检查",
            "难以作出决定",
            "怕乘电车、公共汽车、地铁或火车",
            "呼吸有困难",
            "一阵阵发冷或发热",
            "因为感到害怕而避开某些东西、场合或活动",
            "脑子变空了",
            "身体发麻或刺痛",
            "喉咙有梗塞感",
            "感到对前途没有希望",
            "不能集中注意力",
            "感到身体的某一部分软弱无力",
            "感到紧张或容易紧张",
            "感到手或脚发沉",
            "想到死亡的事",
            "吃得太多",
            "当别人看着您或谈论您时感到不自在",
            "有一些不属于您自己的想法",
            "有想打人或伤害他人的冲动",
            "醒得太早",
            "必须反复洗手、点数目或触摸某些东西",
            "睡得不稳不深",
            "有想摔坏或破坏东西的冲动",
            "有一些别人没有的想法或念头",
            "感到对别人神经过敏",
            "在商店或电影院等人多的地方感到不自在",
            "感到任何事情都很困难",
            "一阵阵恐惧或惊恐",
            "感到在公共场合吃东西很不舒服",
            "经常与人争论",
            "单独一人时神经很紧张",
            "别人对您的成绩没有作出恰当的评价",
            "即使和别人在一起也感到孤单",
            "感到坐立不安心神不宁",
            "感到自己没有什么价值",
            "感到熟悉的东西变成陌生或不象是真的",
            "大叫或摔东西",
            "害怕会在公共场合昏倒",
            "感到别人想占您的便宜",
            "为一些有关\"性\"的想法而很苦恼",
            "认为应该因为自己的过错而受到惩罚",
            "感到要赶快把事情做完",
            "感到自己的身体有严重问题",
            "从未感到和其他人很亲近",
            "感到自己有罪",
            "感到自己的脑子有毛病"
        ]
        
        options = [
            {"value": 1, "label": "没有"},
            {"value": 2, "label": "很轻"},
            {"value": 3, "label": "中等"},
            {"value": 4, "label": "偏重"},
            {"value": 5, "label": "严重"}
        ]
        
        return jsonify({
            'code': 200,
            'message': '获取测评问题成功',
            'data': {
                'questions': questions,
                'options': options
            }
        }), 200
        
    except Exception as e:
        print(f"获取测评问题失败: {str(e)}")
        return jsonify({'code': 500, 'message': '获取测评问题失败，请稍后重试'}), 500