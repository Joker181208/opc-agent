#!/bin/bash
set -e

echo "===================================="
echo "新媒体运营 OPC 智能体 - 启动"
echo "===================================="
echo

# 校验 venv 是否存在
if [ ! -f "backend/venv/bin/activate" ] && [ ! -f "backend/venv/Scripts/activate" ]; then
    echo "错误：backend/venv 不存在，请先运行 bash scripts/setup.sh"
    exit 1
fi

# 校验 node_modules 是否存在
if [ ! -d "frontend/node_modules" ]; then
    echo "错误：frontend/node_modules 不存在，请先运行 bash scripts/setup.sh"
    exit 1
fi

echo "正在启动后端服务..."
cd backend
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
elif [ -f "venv/Scripts/activate" ]; then
    source venv/Scripts/activate
fi
python main.py &
BACKEND_PID=$!
cd ..

echo "等待后端启动..."
sleep 3

echo "正在启动前端服务..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo
echo "===================================="
echo "服务已启动"
echo "===================================="
echo
echo "前端地址: http://localhost:5173"
echo "后端地址: http://localhost:8000"
echo "API 文档: http://localhost:8000/docs"
echo
echo "按 Ctrl+C 停止服务"
echo

wait
