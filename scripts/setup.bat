@echo off
echo ====================================
echo 新媒体运营 OPC 智能体 - 环境设置
echo ====================================
echo.

echo [1/4] 检查 Python...
python --version
if errorlevel 1 (
    echo Python 未安装，请先安装 Python 3.11+
    pause
    exit /b 1
)

echo.
echo [2/4] 安装 Python 依赖...
cd backend
if not exist "venv" (
    python -m venv venv
)
call venv\Scripts\activate
pip install -r requirements.txt
cd ..

echo.
echo [3/4] 检查 Node.js...
node --version
if errorlevel 1 (
    echo Node.js 未安装，请先安装 Node.js 20+
    pause
    exit /b 1
)

echo.
echo [4/4] 安装前端依赖...
cd frontend
call npm install
cd ..

echo.
echo ====================================
echo 设置完成！
echo ====================================
echo.
echo 接下来请：
echo 1. 复制 backend\.env.example 为 backend\.env
echo 2. 在 backend\.env 中填入你的 API Keys
echo 3. 运行 scripts\start.bat 启动服务
echo.
pause
