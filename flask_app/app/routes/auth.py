from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from passlib.hash import pbkdf2_sha256
from ..models.models import User
from .. import db
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# 使用 passlib 实现安全密码哈希（与 user.py 保持一致）
def hash_password(password: str) -> str:
    """使用 pbkdf2_sha256 对密码进行安全哈希"""
    return pbkdf2_sha256.hash(password)

def verify_password(password: str, hashed_password: str) -> bool:
    """验证密码（同时支持旧版 sha256 和新版 pbkdf2_sha256）"""
    # 优先尝试新版 pbkdf2_sha256
    try:
        return pbkdf2_sha256.verify(password, hashed_password)
    except Exception:
        pass
    # 兼容旧版 sha256 哈希（迁移期）
    import hashlib
    old_hash = hashlib.sha256(password.encode()).hexdigest()
    if old_hash == hashed_password:
        return True
    return False

# 创建蓝图
bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    try:
        # 检查请求格式
        if not request.is_json:
            logger.warning('注册请求格式错误：Content-Type 不是 application/json')
            return jsonify({'code': 400, 'message': '请求格式错误，请使用 JSON'}), 400
        
        data = request.get_json()
        
        # 验证请求数据
        if not data or 'username' not in data or 'password' not in data:
            logger.warning(f'注册请求缺少必要参数：{data.keys() if data else "empty"}')
            return jsonify({'code': 400, 'message': '缺少用户名或密码'}), 400
        
        username = data['username'].strip()
        password = data['password']
        
        logger.info(f'用户尝试注册：{username}')
        
        if len(username) < 2 or len(username) > 20:
            logger.warning(f'用户名长度不合法：{username} (长度：{len(username)})')
            return jsonify({'code': 400, 'message': '用户名长度应在 2-20 个字符之间'}), 400
        
        if len(password) < 6:
            logger.warning(f'密码长度不合法：{len(password)} 位')
            return jsonify({'code': 400, 'message': '密码长度不能少于 6 位'}), 400
        
        # 检查用户名是否已存在
        if User.query.filter_by(username=username).first():
            logger.warning(f'用户名已被注册：{username}')
            return jsonify({'code': 400, 'message': '用户名已存在'}), 400
        
        # 检查邮箱是否已存在
        email = data.get('email', '').strip() or None
        if email:
            if User.query.filter_by(email=email).first():
                logger.warning(f'邮箱已被注册：{email}')
                return jsonify({'code': 400, 'message': '邮箱已被注册'}), 400
        
        # 使用安全的 pbkdf2_sha256 哈希密码
        password_hash = hash_password(password)
        
        # 创建新用户
        new_user = User(
            username=username,
            password_hash=password_hash,
            email=email,
            created_at=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        # 创建访问令牌
        access_token = create_access_token(identity=str(new_user.user_id))
        
        logger.info(f'用户注册成功：{username}, user_id={new_user.user_id}')
        
        return jsonify({
            'code': 200,
            'message': '注册成功',
            'data': {
                'user_id': new_user.user_id,
                'username': new_user.username,
                'email': new_user.email,
                'access_token': access_token
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"注册失败：{e}", exc_info=True)
        return jsonify({'code': 500, 'message': '注册失败，请稍后重试'}), 500


@bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    try:
        # 检查请求格式
        if not request.is_json:
            logger.warning('登录请求格式错误：Content-Type 不是 application/json')
            return jsonify({'code': 400, 'message': '请求格式错误，请使用 JSON'}), 400
        
        data = request.get_json()
        
        if data is None:
            logger.warning('登录请求数据为空')
            return jsonify({'code': 400, 'message': '请求数据格式错误，请使用 JSON'}), 400
        
        if 'username' not in data or 'password' not in data:
            logger.warning(f'登录请求缺少必要参数：{data.keys() if data else "empty"}')
            return jsonify({'code': 400, 'message': '缺少用户名或密码'}), 400
        
        username = data['username'].strip()
        password = data['password']
        
        logger.info(f'用户尝试登录：{username}')
        
        # 查找用户
        user = User.query.filter_by(username=username).first()
        
        if not user:
            logger.warning(f'用户不存在：{username}')
            return jsonify({'code': 401, 'message': '用户名或密码错误'}), 401
        
        # 验证密码
        if not verify_password(password, user.password_hash):
            logger.warning(f'用户密码错误：{username}')
            return jsonify({'code': 401, 'message': '用户名或密码错误'}), 401
        
        # 若旧版哈希，自动升级为安全哈希
        import hashlib
        old_hash = hashlib.sha256(password.encode()).hexdigest()
        if user.password_hash == old_hash:
            logger.info(f'用户 {username} 使用旧版哈希，升级为 pbkdf2_sha256')
            user.password_hash = hash_password(password)
        
        # 更新最后登录时间
        user.last_login = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        db.session.commit()
        
        # 创建访问令牌
        access_token = create_access_token(identity=str(user.user_id))
        
        logger.info(f'用户登录成功：{username}, user_id={user.user_id}')
        
        return jsonify({
            'code': 200,
            'message': '登录成功',
            'data': {
                'user_id': user.user_id,
                'username': user.username,
                'email': user.email,
                'access_token': access_token
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"登录失败：{e}", exc_info=True)
        return jsonify({'code': 500, 'message': '登录失败，请稍后重试'}), 500
