#!/usr/bin/env python
"""
生产环境启动脚本
使用 Gunicorn WSGI 服务器提供高性能服务
"""

import os
import sys
from app import create_app

# 设置工作目录
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 创建应用实例
app = create_app()

if __name__ == '__main__':
    # 只在直接运行时执行
    pass
