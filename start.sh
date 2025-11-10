#!/bin/bash

# 启动脚本
echo "正在启动空投自动化系统..."

# 检查并创建数据库目录
mkdir -p database

# 初始化数据库和示例数据
echo "初始化数据库..."
python -m backend.init_data

# 启动应用
echo "启动应用服务器..."
python -m uvicorn backend.app:app --host 0.0.0.0 --port 8000

