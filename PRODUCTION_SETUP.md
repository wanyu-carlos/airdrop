# 生产环境部署指南

本文档说明如何在生产环境（如 Render.com）上部署真实可用的空投自动化工具。

## 核心功能

本工具已实现以下真实链上交互功能：

1. **zkSync Swap** - 使用 SyncSwap 在 zkSync Era 上进行代币交换
2. **LayerZero Bridge** - 使用 Stargate 进行跨链桥接
3. **多钱包管理** - 支持从环境变量加载多个私钥或助记词
4. **交易管理** - 自动重试、gas 价格控制、交易确认
5. **网络配置** - 支持多个链（Ethereum, zkSync, Arbitrum, Base, Scroll, Linea 等）

## 环境变量配置

在 Render.com 或其他部署平台，需要设置以下环境变量：

### 必需的环境变量

```bash
# 钱包私钥（逗号分隔，不要有空格，不要包含0x前缀）
PRIVATE_KEYS=your_private_key_1,your_private_key_2,your_private_key_3

# 或者使用助记词（可选）
MNEMONIC=word1 word2 word3 ... word12
NUM_WALLETS=10  # 从助记词生成的钱包数量

# RPC URLs（至少配置你需要的链）
RPC_URL_ETHEREUM=https://eth.llamarpc.com
RPC_URL_ZKSYNC_ERA=https://mainnet.era.zksync.io
RPC_URL_ARBITRUM=https://arb1.arbitrum.io/rpc
RPC_URL_BASE=https://mainnet.base.org
RPC_URL_SCROLL=https://rpc.scroll.io
RPC_URL_LINEA=https://rpc.linea.build
```

### 可选的环境变量

```bash
# 日志级别
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR

# 任务配置
TASK_INTERVAL_MINUTES=60
MAX_GWEI=50
TRANSACTION_RETRIES=3
```

## 部署步骤

### 1. 准备代码

确保你的代码已推送到 GitHub 仓库（建议使用私有仓库）。

### 2. 在 Render.com 上创建服务

1. 登录 Render.com
2. 点击 "New +" -> "Background Worker"（不是 Web Service）
3. 连接你的 GitHub 仓库
4. 选择仓库和分支

### 3. 配置服务

- **Name**: `airdrop-automation`
- **Region**: 选择离你最近的区域
- **Branch**: `main` 或 `master`
- **Runtime**: `Docker`（会自动检测 Dockerfile）
- **Start Command**: 留空（Dockerfile 中已定义）

### 4. 设置环境变量

在 Render 的 "Environment" 标签页中，添加所有必需的环境变量。

**重要安全提示**：
- 永远不要在代码中硬编码私钥
- 使用 Render 的环境变量功能存储敏感信息
- 考虑使用 Render 的 Secret Files 功能存储配置文件

### 5. 部署

点击 "Create Background Worker"，Render 会自动：
1. 拉取代码
2. 构建 Docker 镜像
3. 启动服务

## 使用方式

### 通过 API 创建项目

```bash
# 创建 zkSync 项目
curl -X POST "https://your-app.onrender.com/api/projects" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "zkSync Era",
    "chain": "zksync",
    "description": "zkSync Era swap tasks"
  }'

# 创建 LayerZero 项目
curl -X POST "https://your-app.onrender.com/api/projects" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "LayerZero Bridge",
    "chain": "arbitrum",
    "description": "LayerZero cross-chain bridge"
  }'
```

### 通过 API 执行任务

```bash
# 执行 swap 任务
curl -X POST "https://your-app.onrender.com/api/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": 1,
    "task_type": "swap",
    "wallet_address": "0x..."
  }'

# 执行 bridge 任务
curl -X POST "https://your-app.onrender.com/api/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": 2,
    "task_type": "bridge",
    "wallet_address": "0x..."
  }'
```

### 自动调度

系统会自动运行周期性任务（根据 `TASK_INTERVAL_MINUTES` 配置），为所有活跃项目执行任务。

## 监控和日志

### 查看日志

在 Render 的 "Logs" 标签页可以实时查看日志输出。

日志文件也会保存在 `logs/` 目录：
- `logs/error.log` - 错误日志
- `logs/combined.log` - 所有日志

### 检查任务状态

```bash
# 获取所有任务
curl "https://your-app.onrender.com/api/tasks"

# 获取特定项目的任务
curl "https://your-app.onrender.com/api/tasks?project_id=1"

# 获取统计信息
curl "https://your-app.onrender.com/api/stats"
```

## 安全建议

1. **私钥管理**
   - 使用环境变量，不要硬编码
   - 定期轮换私钥
   - 使用硬件钱包或冷钱包存储大额资金

2. **RPC 节点**
   - 使用可靠的 RPC 提供商（如 Alchemy, Infura, QuickNode）
   - 设置 RPC 速率限制
   - 监控 RPC 使用情况

3. **Gas 价格**
   - 设置合理的 `MAX_GWEI` 限制
   - 避免在网络拥堵时执行交易

4. **资金管理**
   - 每个钱包只保留必要的资金
   - 定期检查余额
   - 设置告警机制

## 故障排除

### 问题：没有钱包可用

**错误**: `No wallets available. Please set PRIVATE_KEYS environment variable.`

**解决**: 确保在 Render 环境变量中设置了 `PRIVATE_KEYS`。

### 问题：RPC 连接失败

**错误**: `Failed to connect to zksync network`

**解决**: 
1. 检查 RPC URL 是否正确
2. 确认 RPC 提供商的服务状态
3. 尝试使用备用 RPC URL

### 问题：交易失败

**错误**: `Transaction failed` 或 `Transaction reverted`

**解决**:
1. 检查钱包余额是否足够（包括 gas 费用）
2. 检查 gas price 是否过高（调整 `MAX_GWEI`）
3. 查看详细错误日志
4. 确认合约地址和 ABI 是否正确

### 问题：Nonce 错误

**错误**: `nonce too low` 或 `nonce too high`

**解决**:
1. 等待一段时间后重试
2. 检查是否有其他进程在使用同一钱包
3. 确保任务顺序执行（不要并发）

## 扩展功能

### 添加新的交互模块

1. 在 `backend/interactions/` 目录创建新文件
2. 实现交互函数
3. 在 `backend/tasks.py` 中注册新任务类型

### 添加新的网络

1. 在 `backend/core/network_config.py` 的 `NETWORKS` 字典中添加配置
2. 设置对应的环境变量 `RPC_URL_<NETWORK_NAME>`

## 支持

如有问题，请查看：
- 日志文件：`logs/combined.log`
- API 文档：访问 `/docs` 端点（如果启用了 Swagger）

## 注意事项

⚠️ **重要警告**：
- 本工具会执行真实的链上交易，请确保你理解所有风险
- 在测试网充分测试后再使用主网
- 从小额交易开始
- 定期备份数据库和配置
- 监控钱包余额和交易状态

