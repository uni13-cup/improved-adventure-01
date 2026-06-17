@echo off
REM Windows 生产环境构建脚本

echo 🚀 开始构建生产环境...

REM 1. 安装前端依赖
echo 📦 安装前端依赖...
cd vue_app
call npm install

REM 2. 构建前端
echo 🏗️  构建前端...
call npm run build

REM 3. 返回根目录
cd ..

echo ✅ 构建完成！
echo.
echo 启动生产服务器:
echo   gunicorn -w 4 -b 0.0.0.0:5000 --access-logfile access.log deploy:app
echo.
echo 或使用 waitress (Windows 推荐):
echo   waitress-serve --listen=0.0.0.0:5000 deploy:app
echo.
