@echo off
REM 性能测试脚本

echo =====================================
echo  📊 太极健康系统 - 性能测试
echo =====================================
echo.

REM 检查服务器是否运行
curl -s http://localhost:5000 > nul
if %errorlevel% neq 0 (
    echo ❌ 服务器未运行！
    echo.
    echo 请先启动服务器：
    echo   start_production.bat
    echo.
    pause
    exit /b 1
)

echo ✅ 服务器运行正常
echo.

REM 测试首页加载速度
echo =====================================
echo  🚀 测试 1: 首页加载速度
echo =====================================
echo 开始测试...

echo. > test_results.txt
echo 太极健康系统 - 性能测试结果 >> test_results.txt
echo ========================================= >> test_results.txt
echo 测试时间: %date% %time% >> test_results.txt
echo. >> test_results.txt

echo. >> test_results.txt
echo 测试 1: 首页加载速度 >> test_results.txt
echo ---------------------------------------- >> test_results.txt
curl -w "
总时间: %{time_total}s
DNS解析: %{time_namelookup}s
连接时间: %{time_connect}s
首字节时间: %{time_starttransfer}s
" -o /dev/null -s http://localhost:5000/ >> test_results.txt

for /f "delims=" %%i in ('curl -w "%{time_total}" -o nul -s http://localhost:5000/') do set "load_time=%%i"

echo. >> test_results.txt
echo 测试结果： >> test_results.txt
if %load_time% LSS 1 (
    echo ✅ 优秀！首页加载时间: %load_time%s >> test_results.txt
    echo ✅ 优秀！首页加载时间: %load_time%s
) else if %load_time% LSS 2 (
    echo ⚠️  良好。首页加载时间: %load_time%s >> test_results.txt
    echo ⚠️  良好。首页加载时间: %load_time%s
) else (
    echo ❌ 较慢。首页加载时间: %load_time%s >> test_results.txt
    echo ❌ 较慢。首页加载时间: %load_time%s
)

echo.
echo.

REM 测试 API 响应速度
echo =====================================
echo  🎯 测试 2: API 响应速度
echo =====================================
echo 开始测试...

echo. >> test_results.txt
echo 测试 2: API 响应速度 >> test_results.txt
echo ---------------------------------------- >> test_results.txt

for /f "delims=" %%i in ('curl -w "%{time_total}" -o nul -s http://localhost:5000/api/health/status') do set "api_time=%%i"

echo 健康检查 API: %api_time%s >> test_results.txt
if %api_time% LSS 0.1 (
    echo ✅ 健康检查 API: %api_time%s >> test_results.txt
    echo ✅ 健康检查 API: %api_time%s
) else (
    echo ⚠️  健康检查 API: %api_time%s >> test_results.txt
    echo ⚠️  健康检查 API: %api_time%s
)

echo.

REM 测试缓存策略
echo =====================================
echo  🗂️ 测试 3: 缓存策略
echo =====================================
echo 检查响应头...

curl -s -I http://localhost:5000/js/ 2>nul | findstr "Cache-Control" > temp.txt
if %errorlevel% equ 0 (
    echo ✅ 静态资源已配置缓存 >> test_results.txt
    echo ✅ 静态资源已配置缓存
) else (
    echo ⚠️  静态资源未配置缓存 >> test_results.txt
    echo ⚠️  静态资源未配置缓存
)

curl -s -I http://localhost:5000/api/health/status 2>nul | findstr "Cache-Control: no-cache" > temp.txt
if %errorlevel% equ 0 (
    echo ✅ API 已禁用缓存 >> test_results.txt
    echo ✅ API 已禁用缓存
) else (
    echo ⚠️  API 缓存策略未优化 >> test_results.txt
    echo ⚠️  API 缓存策略未优化
)

echo.

REM 测试 Gzip 压缩
echo =====================================
echo  🗜️ 测试 4: Gzip 压缩
echo =====================================
echo 检查压缩状态...

curl -s -I -H "Accept-Encoding: gzip" http://localhost:5000/ 2>nul | findstr "content-encoding: gzip" > temp.txt
if %errorlevel% equ 0 (
    echo ✅ Gzip 压缩已启用 >> test_results.txt
    echo ✅ Gzip 压缩已启用
) else (
    echo ❌ Gzip 压缩未启用 >> test_results.txt
    echo ❌ Gzip 压缩未启用
)

echo.

REM 总结
echo =====================================
echo  📈 测试完成
echo =====================================
echo.
echo 详细结果已保存至: test_results.txt
echo.
echo 推荐标准：
echo   - 首页加载: ^< 1s ✅
echo   - API 响应: ^< 100ms ✅
echo   - Gzip 压缩: 必须启用 ✅
echo.

if exist temp.txt del temp.txt

pause
