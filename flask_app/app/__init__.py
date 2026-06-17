from flask import Flask, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_sqlalchemy import SQLAlchemy
from flask_compress import Compress
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 初始化数据库
db = SQLAlchemy()

# 创建应用实例
def create_app():
    app = Flask(__name__, static_folder='static/dist', static_url_path='/')
    
    # 配置应用
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
    app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'dev-jwt-secret-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///app.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # 生产环境配置
    app.config['COMPRESS_REGISTER'] = True
    app.config['COMPRESS_MIMETYPES'] = [
        'text/html', 'text/css', 'text/xml',
        'application/json', 'application/javascript',
        'application/font-woff', 'application/font-ttf',
        'image/svg+xml', 'image/png', 'image/jpeg'
    ]
    
    # 初始化扩展
    db.init_app(app)
    CORS(app)
    JWTManager(app)
    Compress(app)  # 启用 Gzip 压缩
    
    # 导入并注册蓝图
    from .routes import auth, health, symptoms, actions, mental, user, ai_chat
    
    app.register_blueprint(auth.bp)
    app.register_blueprint(health.bp)
    app.register_blueprint(symptoms.bp)
    app.register_blueprint(actions.bp)
    app.register_blueprint(mental.bp)
    app.register_blueprint(user.bp)
    app.register_blueprint(ai_chat.bp)
    
    # SPA 路由支持 - 所有非 API 请求返回 index.html
    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve_vue_app(path):
        if path.startswith('api/'):
            return {'error': 'API not found'}, 404
        return send_from_directory(app.static_folder, 'index.html')
    
    return app