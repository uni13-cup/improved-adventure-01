from app import create_app
from app.models.migrations import init_db

app = create_app()

# 初始化数据库
with app.app_context():
    init_db(app)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)