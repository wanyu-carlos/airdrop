# 部署指南

## Render 部署步骤

### 1. 准备代码仓库

将代码推送到 GitHub 仓库。

### 2. 在 Render 创建服务

1. 登录 [Render](https://render.com)
2. 点击 "New +" -> "Web Service"
3. 连接你的 GitHub 仓库
4. 选择 `airdrop` 仓库

### 3. 配置服务

**基本设置：**
- **Name**: airdrop-automation
- **Environment**: Docker
- **Region**: 选择离你最近的区域
- **Branch**: main (或你的主分支)
- **Root Directory**: 留空（或设置为 `airdrop` 如果仓库在子目录）

**Docker 设置：**
- **Dockerfile Path**: `Dockerfile`
- **Docker Context**: `.`

**环境变量：**
```
DATABASE_URL=sqlite:///./database/airdrop.db
API_HOST=0.0.0.0
API_PORT=8000
TASK_INTERVAL_MINUTES=60
MAX_CONCURRENT_TASKS=5
```

**可选环境变量（如果使用真实 RPC）：**
```
RPC_URL=https://mainnet.infura.io/v3/your_key
WALLET_PRIVATE_KEY=your_private_key_here
ETHERSCAN_API_KEY=your_etherscan_key
```

### 4. 部署

1. 点击 "Create Web Service"
2. Render 会自动构建 Docker 镜像
3. 等待部署完成（通常需要 5-10 分钟）

### 5. 访问服务

部署完成后，Render 会提供一个 URL，例如：
- `https://airdrop-automation.onrender.com`

访问该 URL 即可使用前端界面。

## 本地 Docker 部署

### 使用 Docker Compose

```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

### 使用 Docker 直接运行

```bash
# 构建镜像
docker build -t airdrop-automation .

# 运行容器
docker run -d \
  -p 8000:8000 \
  -v $(pwd)/database:/app/database \
  -e DATABASE_URL=sqlite:///./database/airdrop.db \
  --name airdrop \
  airdrop-automation
```

## 本地开发部署

### 后端

```bash
cd backend
pip install -r ../requirements.txt
python -m backend.init_data  # 初始化示例数据
python -m uvicorn backend.app:app --host 0.0.0.0 --port 8000 --reload
```

### 前端

```bash
cd frontend
npm install
npm start
```

前端会在 http://localhost:3000 启动，后端在 http://localhost:8000。

## 数据库备份

SQLite 数据库文件位于 `database/airdrop.db`。

**备份：**
```bash
cp database/airdrop.db database/airdrop.db.backup
```

**恢复：**
```bash
cp database/airdrop.db.backup database/airdrop.db
```

## 故障排查

### 1. 构建失败

- 检查 Dockerfile 是否正确
- 查看 Render 构建日志
- 确保所有依赖都在 requirements.txt 中

### 2. 服务无法启动

- 检查环境变量是否正确设置
- 查看应用日志：`docker-compose logs`
- 确保端口 8000 未被占用

### 3. 数据库错误

- 确保数据库目录有写权限
- 检查 DATABASE_URL 环境变量
- 尝试重新初始化数据库

### 4. 前端无法访问

- 检查前端构建是否成功
- 确认静态文件路径正确
- 查看浏览器控制台错误

## 性能优化

### Render 免费版限制

- 服务在 15 分钟无活动后会休眠
- 首次访问需要等待服务唤醒（约 30-60 秒）
- 建议升级到付费计划以获得更好的性能

### 优化建议

1. **使用 PostgreSQL**（Render 提供免费 PostgreSQL）
   - 修改 DATABASE_URL 为 PostgreSQL 连接字符串
   - 更新 models.py 中的数据库配置

2. **添加健康检查**
   - 使用外部监控服务定期访问 `/api/health`
   - 保持服务活跃

3. **优化 Docker 镜像**
   - 使用多阶段构建（已实现）
   - 减少镜像大小

## 安全建议

⚠️ **重要安全提示：**

1. **不要提交私钥到代码仓库**
   - 使用环境变量存储敏感信息
   - 使用 Render 的 Secret 环境变量功能

2. **限制 API 访问**
   - 在生产环境中添加认证
   - 使用 API Key 或 JWT 令牌

3. **定期更新依赖**
   - 检查安全漏洞
   - 更新到最新版本

4. **数据库加密**
   - 对于敏感数据，考虑使用加密数据库
   - 定期备份数据

