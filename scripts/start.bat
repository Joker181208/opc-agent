@echo off
echo ====================================
echo 新媒体运营 OPC 智能体 - 启动
echo ====================================
echo.

REM 启动后端
echo 正在启动后端服务...
start "OPC Backend" cmd /k "cd backend && call venv\Scripts\activate && python main.py"

REM 等待一下
timeout /t 3 /nobreak >nul

REM 启动前端
echo 正在启动前端服务...
start "OPC Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ====================================
echo 服务正在启动...
echo ====================================
echo.
echo 前端地址: http://localhost:5173
echo 后端地址: http://localhost:8000
echo API 文档: http://localhost:8000/docs
echo.
echo 按任意键关闭此窗口（服务会继续运行）...
pause >nul
