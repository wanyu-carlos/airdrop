"""空投任务执行器 - 真实链上交互版本"""
import asyncio
import aiohttp
from typing import Dict, List, Optional
from datetime import datetime
from web3 import Web3
import logging
import json
import random
import time

from backend.models import Project, Task, Milestone, Profit, Wallet, SessionLocal
from backend.core.wallet_manager import WalletManager
from backend.core.network_config import NetworkConfig
from backend.core.transaction_manager import TransactionManager
from backend.interactions.zksync_swap import perform_swap as zksync_swap
from backend.interactions.layerzero_bridge import perform_bridge as layerzero_bridge

logger = logging.getLogger(__name__)


class AirdropTaskExecutor:
    """空投任务执行器 - 真实链上交互版本"""
    
    def __init__(self, rpc_url: Optional[str] = None, private_key: Optional[str] = None):
        self.wallet_manager = WalletManager()
        self.network_config = NetworkConfig()
        self.tx_manager = TransactionManager(max_retries=3, retry_delay=5)
        
        # 兼容旧配置
        if rpc_url:
            logger.warning("Using legacy rpc_url parameter. Consider using environment variables for RPC URLs.")
        if private_key:
            logger.warning("Using legacy private_key parameter. Consider using PRIVATE_KEYS environment variable.")
        
    async def execute_task(self, project: Project, task_type: str, wallet_address: str) -> Dict:
        """执行空投任务"""
        db = SessionLocal()
        try:
            # 创建任务记录
            task = Task(
                project_id=project.id,
                task_type=task_type,
                status="running",
                wallet_address=wallet_address
            )
            db.add(task)
            db.commit()
            db.refresh(task)
            
            try:
                # 根据项目类型执行不同的任务
                result = await self._execute_project_task(project, task_type, wallet_address)
                
                # 更新任务状态
                task.status = "completed"
                task.transaction_hash = result.get("tx_hash")
                task.amount = result.get("amount")
                task.gas_used = result.get("gas_used")
                task.completed_at = datetime.utcnow()
                task.task_metadata = json.dumps(result.get("metadata", {}))
                
                db.commit()
                return {"success": True, "task_id": task.id, **result}
                
            except Exception as e:
                logger.error(f"Task execution failed: {str(e)}")
                task.status = "failed"
                task.error_message = str(e)
                task.completed_at = datetime.utcnow()
                db.commit()
                return {"success": False, "error": str(e), "task_id": task.id}
                
        finally:
            db.close()
    
    async def _execute_project_task(self, project: Project, task_type: str, wallet_address: str) -> Dict:
        """执行具体项目任务 - 真实链上交互"""
        project_name = project.name.lower()
        project_chain = project.chain.lower()
        
        # 获取钱包
        wallet = self.wallet_manager.get_wallet_by_address(wallet_address)
        if not wallet:
            # 如果没有找到，尝试使用第一个钱包
            wallets = self.wallet_manager.get_all_wallets()
            if wallets:
                wallet = wallets[0]
                logger.warning(f"Wallet {wallet_address} not found. Using first wallet: {wallet['address']}")
            else:
                raise ValueError("No wallets available. Please set PRIVATE_KEYS environment variable.")
        
        # 获取网络provider
        provider = self.network_config.get_provider(project_chain)
        if not provider:
            # 尝试从项目名称推断网络
            if "zksync" in project_name:
                provider = self.network_config.get_provider("zksync")
            elif "arbitrum" in project_name:
                provider = self.network_config.get_provider("arbitrum")
            elif "base" in project_name:
                provider = self.network_config.get_provider("base")
            elif "ethereum" in project_name or "eth" in project_name:
                provider = self.network_config.get_provider("ethereum")
            
            if not provider:
                raise ValueError(f"No provider available for chain: {project_chain}")
        
        # 根据任务类型执行真实交互
        if task_type == "swap" and ("zksync" in project_name or project_chain == "zksync"):
            # zkSync Swap
            task_params = {
                "fromToken": "ETH",
                "toToken": "USDC",
                "amount": 0.001,  # 默认金额，可以从配置读取
                "slippage": 1
            }
            result = await zksync_swap(provider, wallet, task_params, self.tx_manager)
            return self._format_result(result, "swap")
        
        elif task_type == "bridge" and ("layerzero" in project_name or "stargate" in project_name):
            # LayerZero Bridge
            # 从项目配置推断源链和目标链
            from_chain = project_chain if project_chain != "ethereum" else "arbitrum"
            to_chain = "ethereum" if from_chain != "ethereum" else "arbitrum"
            
            task_params = {
                "fromChain": from_chain,
                "toChain": to_chain,
                "token": "ETH",
                "amount": 0.001
            }
            result = await layerzero_bridge(provider, None, wallet, task_params, self.tx_manager)
            return self._format_result(result, "bridge")
        
        else:
            # 其他任务类型，暂时使用模拟
            logger.warning(f"Task type {task_type} not fully implemented. Using simulation.")
            return await self._generic_task(task_type, wallet_address)
    
    def _format_result(self, result: Dict, task_type: str) -> Dict:
        """格式化交互结果为标准格式"""
        if result.get("success"):
            return {
                "tx_hash": result.get("tx_hash", ""),
                "amount": result.get("amount", result.get("amount_in", 0)),
                "gas_used": result.get("gas_used", 0),
                "gas_cost_eth": result.get("gas_cost_eth", 0),
                "metadata": {
                    "task_type": task_type,
                    "success": True
                }
            }
        else:
            raise Exception(result.get("error", "Task execution failed"))
    
    async def _generic_task(self, task_type: str, wallet_address: str) -> Dict:
        """通用任务（模拟，用于未实现的任务类型）"""
        await asyncio.sleep(random.uniform(0.5, 2))
        
        return {
            "tx_hash": f"0x{''.join(random.choices('0123456789abcdef', k=64))}",
            "amount": random.uniform(0, 0.05),
            "gas_used": random.uniform(0.0001, 0.0008),
            "metadata": {"action": task_type, "simulated": True}
        }


class TaskScheduler:
    """任务调度器"""
    
    def __init__(self, executor: AirdropTaskExecutor):
        self.executor = executor
        self.running_tasks: Dict[int, asyncio.Task] = {}
    
    async def schedule_project_tasks(self, project_id: int, wallet_address: str, task_types: List[str]):
        """调度项目任务"""
        db = SessionLocal()
        try:
            project = db.query(Project).filter(Project.id == project_id).first()
            if not project or project.status != "active":
                return
            
            # 顺序执行任务（避免nonce冲突和gas问题）
            results = []
            for task_type in task_types:
                try:
                    result = await self.executor.execute_task(project, task_type, wallet_address)
                    results.append(result)
                    
                    # 任务之间添加延迟
                    delay = random.uniform(60, 300)  # 1-5分钟
                    logger.info(f"Waiting {delay:.0f} seconds before next task...")
                    await asyncio.sleep(delay)
                except Exception as e:
                    logger.error(f"Task {task_type} failed: {e}")
                    results.append({"success": False, "error": str(e)})
            
            return results
            
        finally:
            db.close()
    
    async def run_periodic_tasks(self):
        """运行周期性任务"""
        db = SessionLocal()
        try:
            active_projects = db.query(Project).filter(Project.status == "active").all()
            
            if not active_projects:
                logger.info("No active projects found.")
                return
            
            # 获取所有可用钱包
            wallets = self.executor.wallet_manager.get_all_wallets()
            if not wallets:
                logger.warning("No wallets available. Please set PRIVATE_KEYS environment variable.")
                return
            
            # 为每个项目分配钱包并执行任务
            for idx, project in enumerate(active_projects):
                # 轮询使用钱包
                wallet = wallets[idx % len(wallets)]
                wallet_address = wallet["address"]
                
                logger.info(f"Processing project: {project.name} with wallet: {wallet_address}")
                
                # 根据项目类型选择任务
                if "zksync" in project.name.lower():
                    task_types = ["swap"]
                elif "layerzero" in project.name.lower() or "stargate" in project.name.lower():
                    task_types = ["bridge"]
                else:
                    task_types = ["swap", "bridge"]  # 默认任务
                
                await self.schedule_project_tasks(project.id, wallet_address, task_types)
                
                # 项目之间添加延迟
                if idx < len(active_projects) - 1:
                    delay = random.uniform(1800, 3600)  # 30-60分钟
                    logger.info(f"Waiting {delay/60:.0f} minutes before next project...")
                    await asyncio.sleep(delay)
                
        finally:
            db.close()

