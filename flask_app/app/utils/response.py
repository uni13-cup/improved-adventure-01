"""
统一 API 响应工具函数
消除各路由中重复的响应结构，提升代码可维护性
"""
from flask import jsonify
from typing import Any, Optional


def success(data: Any = None, message: str = '操作成功', status_code: int = 200):
    """返回成功响应"""
    payload = {'code': 200, 'message': message}
    if data is not None:
        payload['data'] = data
    return jsonify(payload), status_code


def error(message: str, code: int = 400, status_code: Optional[int] = None):
    """返回错误响应"""
    if status_code is None:
        status_code = code
    return jsonify({'code': code, 'message': message}), status_code


def not_found(message: str = '资源不存在'):
    return error(message, code=404, status_code=404)


def unauthorized(message: str = '请先登录'):
    return error(message, code=401, status_code=401)


def server_error(message: str = '服务器内部错误，请稍后重试'):
    return error(message, code=500, status_code=500)


def paginated(items, total: int, page: int = 1, per_page: int = 20, message: str = '获取成功'):
    """返回分页响应"""
    return success(
        data={
            'items': items,
            'total': total,
            'page': page,
            'per_page': per_page,
            'pages': (total + per_page - 1) // per_page
        },
        message=message
    )
