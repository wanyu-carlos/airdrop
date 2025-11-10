# 使用指南

## 功能说明

### 1. 项目管理

- **创建项目**：在"项目"标签页点击"新建项目"按钮
- **项目状态**：
  - `active`: 活跃状态，会自动执行任务
  - `paused`: 暂停状态，不会执行任务
  - `completed`: 已完成状态

### 2. 任务执行

系统会自动为每个活跃项目执行以下类型的任务：

- **bridge**: 跨链桥接操作
- **swap**: 代币交换操作
- **stake**: 质押操作

任务执行状态：
- `pending`: 等待执行
- `running`: 正在执行
- `completed`: 已完成
- `failed`: 执行失败

### 3. 收益追踪

在"收益"标签页可以：
- 查看所有项目的收益汇总
- 按项目查看收益详情
- 按代币类型查看收益
- 查看总收益（USD）

### 4. 里程碑管理

在"里程碑"标签页可以：
- 创建关键节点
- 标记里程碑完成状态
- 设置目标日期
- 追踪项目进度

## API 使用

### 获取所有项目

```bash
curl http://localhost:8000/api/projects
```

### 创建新项目

```bash
curl -X POST http://localhost:8000/api/projects \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Project",
    "chain": "ethereum",
    "description": "项目描述"
  }'
```

### 创建任务

```bash
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": 1,
    "task_type": "bridge",
    "wallet_address": "0x..."
  }'
```

### 获取收益汇总

```bash
curl http://localhost:8000/api/profits/summary
```

### 获取统计信息

```bash
curl http://localhost:8000/api/stats
```

## 配置说明

### 任务执行间隔

在环境变量中设置 `TASK_INTERVAL_MINUTES` 来控制任务执行间隔（默认 60 分钟）。

### 并发任务数

设置 `MAX_CONCURRENT_TASKS` 来控制最大并发任务数（默认 5）。

### RPC 配置

如果需要连接真实的区块链网络，需要配置：

```
RPC_URL=https://mainnet.infura.io/v3/your_key
WALLET_PRIVATE_KEY=your_private_key_here
```

⚠️ **注意**：当前版本使用模拟数据，不会真正执行链上交易。

## 数据初始化

首次运行会自动创建示例项目：

- LayerZero
- ZkSync
- Starknet
- Base
- Scroll
- Linea

每个项目会自动创建 3 个示例里程碑。

## 数据库

数据库文件位于 `database/airdrop.db`（SQLite）。

### 备份数据库

```bash
cp database/airdrop.db database/airdrop.db.backup
```

### 重置数据库

删除数据库文件后重新运行初始化：

```bash
rm database/airdrop.db
python -m backend.init_data
```

## 常见问题

### Q: 任务一直显示 pending 状态？

A: 检查任务调度器是否正常运行，查看应用日志。

### Q: 前端无法加载？

A: 确保前端已构建（`cd frontend && npm run build`），或使用开发模式（`npm start`）。

### Q: 如何添加新的空投项目？

A: 在 `backend/tasks.py` 中添加新的项目处理函数，然后在 `_execute_project_task` 方法中添加路由。

### Q: 如何修改任务执行逻辑？

A: 编辑 `backend/tasks.py` 中的相应项目函数，实现真实的链上交互逻辑。

## 安全建议

1. **私钥管理**：
   - 永远不要将私钥提交到代码仓库
   - 使用环境变量或密钥管理服务
   - 考虑使用硬件钱包

2. **API 安全**：
   - 在生产环境中添加认证
   - 使用 HTTPS
   - 限制 API 访问来源

3. **数据备份**：
   - 定期备份数据库
   - 记录重要交易哈希
   - 保存收益记录

