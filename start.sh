#!/bin/bash

# PuppyVoice 快速启动脚本

echo "🐕 PuppyVoice - AI 宠物视频配音生成器"
echo "========================================"
echo ""


# 启动后端
echo ""
echo "启动后端服务..."
cd backend
uv run bootstrap.py &
BACKEND_PID=$!
echo "✓ 后端启动完成 (PID: $BACKEND_PID)"

# 等待后端启动
sleep 2

# 启动前端
echo ""
echo "启动前端服务..."
cd ../frontend
npm run dev &
FRONTEND_PID=$!
echo "✓ 前端启动完成 (PID: $FRONTEND_PID)"

echo ""
echo "========================================"
echo "🎉 服务已启动！"
echo ""
echo "后端:  http://localhost:8000"
echo "前端:  http://localhost:5173"
echo ""
echo "按 Ctrl+C 停止服务"
echo "========================================"

# 等待进程
wait
