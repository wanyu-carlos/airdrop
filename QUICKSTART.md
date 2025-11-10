# 快速开始指南

## 5 分钟快速启动

### 方式一：Docker（推荐）

```bash
# 1. 进入项目目录
cd airdrop

# 2. 启动服务
docker-compose up -d

# 3. 访问 http://localhost:8000
```

### 方式二：本地开发

```bash
# 1. 安装后端依赖
pip install -r requirements.txt

# 2. 初始化数据库
python -m backend.init_data

# 3. 启动后端（终端1）
python -m uvicorn backend.app:app --host 0.0.0.0 --port 8000 --reload

# 4. 安装前端依赖并启动（终端2）
cd frontend
npm install
npm start
```

## 验证安装

1. 访问 http://localhost:8000/api/health
   - 应该返回 `{"status": "healthy", ...}`

2. 访问 http://localhost:8000/api/projects
   - 应该返回项目列表（包含 6 个示例项目）

3. 访问 http://localhost:8000
   - 应该看到前端界面（如果已构建）或 API 信息

## 下一步

- 查看 [README.md](./README.md) 了解完整功能
- 查看 [USAGE.md](./USAGE.md) 学习如何使用
- 查看 [DEPLOY.md](./DEPLOY.md) 了解部署到 Render

## 常见问题

**Q: 端口被占用？**
```bash
# 修改 docker-compose.yml 中的端口映射，或
# 修改 backend/config.py 中的 API_PORT
```

**Q: 前端构建失败？**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run build
```

**Q: 数据库错误？**
```bash
rm -rf database/*.db
python -m backend.init_data
```

