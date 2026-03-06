@echo off
echo 启动校园百事通系统...

echo.
echo 1. 初始化MySQL数据库...
cd backend
python init_database.py

echo.
echo 2. 启动后端服务...
start "Flask Backend" python app.py

echo.
echo 3. 等待后端启动完成...
timeout /t 5 /nobreak > nul

echo.
echo 4. 启动前端服务...
cd ../frontend
start "Vue Frontend" npm run dev

echo.
echo 系统启动完成！
echo 后端地址: http://localhost:5000
echo 前端地址: http://localhost:3000
echo.
echo 按任意键退出...
pause > nul 