@echo off
REM Windows 生产环境一键启动脚本

echo =====================================
echo  🚀 太极健康系统 - 生产环境启动
echo =====================================
echo.

REM 检查前端是否已构建
if not exist "static\dist\index.html" (
    echo ❌ 错误：前端未构建！
    echo.
    echo 请先运行构建脚本：
    echo   build.bat
    echo.
    pause
    exit /b 1
)

echo ✅ 前端构建已存在

REM 检查 waitress 是否安装
python -c "import waitress" 2>nul
if %errorlevel% neq 0 (
    echo 📦 安装 waitress 服务器...
    pip install waitress
)

echo.
echo =====================================
echo  🎯 启动生产服务器
echo =====================================
echo.
echo 配置：
echo   - 服务器：Waitress (推荐 for Windows)
echo   - 进程：8 线程
echo   - 地址：0.0.0.0:5000
echo   - 日志：控制台输出
echo.
echo 访问地址：
echo   - 本机：http://localhost:5000
echo   - 局域网：http://%COMPUTERNAME%:5000 或 http://[你的IP]:5000
echo.
echo 按 Ctrl+C 停止服务器
echo =====================================
echo.

REM 启动生产服务器
waitress-serve --listen=0.0.0.0:5000 --threads=8 deploy:app

pause
