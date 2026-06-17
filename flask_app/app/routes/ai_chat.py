from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required
import logging
import os
import http.client
import json

logger = logging.getLogger(__name__)

bp = Blueprint('ai', __name__, url_prefix='/api/ai')

DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY', '')
DEEPSEEK_BASE_URL = os.environ.get('DEEPSEEK_BASE_URL', 'api.deepseek.com')
MODEL_NAME = os.environ.get('DEEPSEEK_MODEL', 'deepseek-chat')

SYSTEM_PROMPT = """你是一位专业的AI健康助手，名叫"太极健康助手"。你的职责是：
1. 回答用户关于健康、疾病预防、营养饮食、运动健身等方面的问题
2. 提供科学的健康建议和指导
3. 始终提醒用户，如有严重健康问题应及时就医
4. 回答要专业、友好、有耐心
5. 如果遇到不确定的问题，建议用户咨询专业医生

请用中文回答问题。"""


def get_api_key():
    """获取 API Key"""
    api_key = os.environ.get('DEEPSEEK_API_KEY', '')
    if not api_key:
        api_key = os.environ.get('DASHSCOPE_API_KEY', '')
    if not api_key:
        api_key = current_app.config.get('DEEPSEEK_API_KEY', '')
    return api_key


def check_api_configured():
    """检查 API 是否已配置"""
    api_key = get_api_key()
    return bool(api_key)


def call_deepseek(message, history=None):
    """调用 DeepSeek API"""
    api_key = get_api_key()

    if not api_key:
        return None, "API Key 未配置"

    try:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        
        if history:
            messages.extend(history)

        messages.append({
            'role': 'user',
            'content': message
        })

        conn = http.client.HTTPSConnection(DEEPSEEK_BASE_URL)
        payload = json.dumps({
            'model': MODEL_NAME,
            'messages': messages,
            'temperature': 0.7,
            'max_tokens': 2000
        })
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        conn.request('POST', '/v1/chat/completions', payload, headers)
        response = conn.getresponse()
        data = response.read().decode('utf-8')
        result = json.loads(data)

        if response.status == 200:
            content = result['choices'][0]['message']['content']
            return content, None
        else:
            error_msg = result.get('error', {}).get('message', data[:200])
            logger.error(f"DeepSeek API 错误: {response.status}, {error_msg}")
            return None, f"API 错误: {error_msg}"

    except Exception as e:
        logger.error(f"调用 DeepSeek API 异常: {e}", exc_info=True)
        return None, f"服务异常: {str(e)}"


@bp.route('/chat', methods=['POST'])
@jwt_required()
def chat():
    """AI聊天接口"""
    try:
        if not request.is_json:
            return jsonify({'code': 400, 'message': '请求格式错误'}), 400

        data = request.get_json()
        message = data.get('message', '').strip()
        history = data.get('history', [])

        if not message:
            return jsonify({'code': 400, 'message': '消息不能为空'}), 400

        logger.info(f'AI聊天请求: {message[:100]}...')

        if not check_api_configured():
            return jsonify({
                'code': 503,
                'message': 'AI 服务暂未配置',
                'reply': '抱歉，AI 服务暂未开放，请稍后再试。'
            }), 503

        reply, error = call_deepseek(message, history)

        if error:
            logger.error(f"AI聊天失败: {error}")
            return jsonify({
                'code': 500,
                'message': error,
                'reply': '抱歉，AI 服务暂时不可用，请稍后重试。'
            }), 500

        logger.info(f'AI聊天回复: {reply[:100]}...')

        return jsonify({
            'code': 200,
            'message': 'success',
            'reply': reply
        }), 200

    except Exception as e:
        logger.error(f"AI聊天失败：{e}", exc_info=True)
        return jsonify({'code': 500, 'message': '服务暂时不可用'}), 500


@bp.route('/health-tips', methods=['GET'])
@jwt_required()
def health_tips():
    """获取健康小贴士"""
    tips = [
        '每天喝足够的水，保持身体水分充足。',
        '保持规律的作息时间，睡眠充足对健康至关重要。',
        '适度运动，每周至少150分钟中等强度运动。',
        '均衡饮食，多吃蔬菜水果，少吃加工食品。',
        '定期体检，及时发现和预防潜在健康问题。',
        '保持良好的心态，学会放松和减压。',
        '戒烟限酒，减少对身体的伤害。',
        '注意用眼健康，每隔一段时间让眼睛休息。',
        '保持正确坐姿，预防颈椎和腰椎问题。',
        '勤洗手，预防疾病传播。'
    ]
    return jsonify({
        'code': 200,
        'message': 'success',
        'tips': tips
    }), 200


@bp.route('/status', methods=['GET'])
def status():
    """检查 AI 服务状态"""
    configured = check_api_configured()
    return jsonify({
        'code': 200,
        'message': 'success',
        'configured': configured,
        'model': MODEL_NAME if configured else None
    }), 200
