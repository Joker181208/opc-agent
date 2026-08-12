#!/bin/bash

echo "===================================="
echo "新媒体运营 OPC 智能体 - 启动"
echo "===================================="
echo

echo "正在启动后端服务..."
cd backend
source venv/bin/activate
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
