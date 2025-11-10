# 快速开始 - 生产环境

## 1. 环境变量设置

在 Render.com 或其他部署平台设置以下环境变量：

### 必需变量

```bash
# 方式1: 使用私钥列表（推荐）
PRIVATE_KEYS=私钥1,私钥2,私钥3  # 逗号分隔，不要空格，不要0x前缀

# 方式2: 使用助记词（可选）
MNEMONIC=word1 word2 ... word12
NUM_WALLETS=10

# RPC URLs（至少配置你需要的链）
RPC_URL_ETHEREUM=https://eth.llamarpc.com
RPC_URL_ZKSYNC_ERA=https://mainnet.era.zksync.io
RPC_URL_ARBITRUM=https://arb1.arbitrum.io/rpc
```

### 推荐使用可靠的 RPC 提供商

- **Alchemy**: `https://eth-mainnet.g.alchemy.com/v2/YOUR_API_KEY`
- **Infura**: `https://mainnet.infura.io/v3/YOUR_API_KEY`
- **QuickNode**: `https://YOUR_ENDPOINT.quiknode.pro/YOUR_API_KEY`

## 2. 部署到 Render.com

1. 推送代码到 GitHub（私有仓库）
2. 在 Render 创建 **Background Worker**（不是 Web Service）
3. 连接 GitHub 仓库
4. 设置所有环境变量
5. 部署

## 3. 创建项目

通过 API 创建项目：

```bash
# zkSync Swap 项目
curl -X POST "https://your-app.onrender.com/api/projects" \
  -H "Content-Type: application/json" \
  -d '{"name": "zkSync Era", "chain": "zksync"}'

# LayerZero Bridge 项目
curl -X POST "https://your-app.onrender.com/api/projects" \
  -H "Content-Type: application/json" \
  -d '{"name": "LayerZero", "chain": "arbitrum"}'
```

## 4. 执行任务

系统会自动运行周期性任务，或手动触发：

```bash
# 手动执行任务
curl -X POST "https://your-app.onrender.com/api/tasks" \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": 1,
    "task_type": "swap",
    "wallet_address": "0x..."
  }'
```

## 5. 监控

- **日志**: Render Logs 标签页
- **任务状态**: `GET /api/tasks`
- **统计**: `GET /api/stats`

## 安全提示

⚠️ **重要**：
- 确保私钥安全，不要泄露
- 从小额开始测试
- 监控钱包余额
- 设置合理的 gas 上限

## 已实现功能

✅ zkSync Era Swap (SyncSwap)
✅ LayerZero Bridge (Stargate)
✅ 多钱包管理
✅ 交易重试机制
✅ Gas 价格控制
✅ 自动任务调度

## 下一步

查看 `PRODUCTION_SETUP.md` 获取详细文档。

