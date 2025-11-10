# 自动空投脚本系统

一个支持多项目并发执行的自动空投脚本系统，包含前端界面和数据库追踪功能。

## 功能特性

- 🚀 支持多个热门项目的自动空投任务
- 📊 实时追踪收益和项目进度
- 🎯 关键节点监控和提醒
- 💾 轻量级 SQLite 数据库存储
- 🐳 Docker 容器化部署
- 🌐 现代化 Web 前端界面

## 项目结构

```
airdrop/
├── backend/          # 后端服务
│   ├── app.py       # FastAPI 主应用
│   ├── models.py    # 数据库模型
│   ├── tasks.py     # 空投任务执行器
│   └── config.py    # 配置文件
├── frontend/        # 前端应用
│   ├── src/         # React 源码
│   └── public/      # 静态资源
├── database/        # 数据库文件
├── Dockerfile       # Docker 镜像配置
├── docker-compose.yml  # Docker Compose 配置
└── requirements.txt # Python 依赖

```

## 快速开始

### 本地开发

1. 安装依赖：
```bash
# 后端
pip install -r requirements.txt

# 前端
cd frontend
npm install
cd ..
```

2. 初始化数据库：
```bash
python -m backend.init_data
```

3. 启动后端：
```bash
python -m uvicorn backend.app:app --host 0.0.0.0 --port 8000 --reload
```

4. 启动前端（新终端）：
```bash
cd frontend
npm start
```

5. 访问：
   - 前端：http://localhost:3000
   - API：http://localhost:8000
   - API 文档：http://localhost:8000/docs

### Docker 部署

1. 构建并启动：
```bash
docker-compose up -d
```

2. 查看日志：
```bash
docker-compose logs -f
```

3. 访问服务：
   - 前端和 API：http://localhost:8000
   - API 文档：http://localhost:8000/docs

### Render 部署

详细部署步骤请参考 [DEPLOY.md](./DEPLOY.md)

简要步骤：
1. 将代码推送到 GitHub
2. 在 Render 创建新的 Web Service
3. 选择 Docker 环境
4. 使用提供的 Dockerfile
5. 设置环境变量
6. 部署并访问提供的 URL

## 环境变量

创建 `.env` 文件并配置：

```
# 数据库配置
DATABASE_URL=sqlite:///./database/airdrop.db

# API 配置
API_HOST=0.0.0.0
API_PORT=8000

# 前端配置
FRONTEND_PORT=3000

# 空投配置
WALLET_PRIVATE_KEY=your_private_key_here
RPC_URL=https://mainnet.infura.io/v3/your_key
```

## 支持的项目

系统支持以下热门项目的空投任务：

- LayerZero
- ZkSync
- Starknet
- Base
- Scroll
- Linea
- 更多项目持续添加中...

## 注意事项

⚠️ **安全提示**：
- 请妥善保管私钥，不要提交到代码仓库
- 建议使用环境变量或密钥管理服务
- 定期备份数据库文件

## 许可证

MIT License

