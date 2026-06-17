from flask import request, jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from functools import wraps


def jwt_required():
    """JWT认证装饰器，用于保护需要认证的API端点"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                # 验证JWT令牌
                verify_jwt_in_request()
                # 获取用户ID
                user_id = get_jwt_identity()
                # 将用户ID传递给视图函数
                return f(user_id, *args, **kwargs)
            except Exception as e:
                print(f"JWT认证失败: {str(e)}")
                return jsonify({'code': 401, 'message': '请先登录'}), 401
        return decorated_function
    return decorator


def get_current_user_id():
    """获取当前登录用户的ID"""
    try:
        verify_jwt_in_request(optional=True)
        user_id = get_jwt_identity()
        return user_id
    except:
        return None