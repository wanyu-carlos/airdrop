"""空投任务执行器"""
import asyncio
import aiohttp
from typing import Dict, List, Optional
from datetime import datetime
from web3 import Web3
import logging
from backend.models import Project, Task, Milestone, Profit, Wallet, SessionLocal
import json
import random
import time

logger = logging.getLogger(__name__)


class AirdropTaskExecutor:
    """空投任务执行器"""
    
    def __init__(self, rpc_url: Optional[str] = None, private_key: Optional[str] = None):
        self.rpc_url = rpc_url
        self.private_key = private_key
        self.w3 = Web3(Web3.HTTPProvider(rpc_url)) if rpc_url else None
        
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
        """执行具体项目任务"""
        project_name = project.name.lower()
        
        # LayerZero 任务
        if "layerzero" in project_name:
            return await self._layerzero_task(task_type, wallet_address)
        
        # ZkSync 任务
        elif "zksync" in project_name:
            return await self._zksync_task(task_type, wallet_address)
        
        # Starknet 任务
        elif "starknet" in project_name:
            return await self._starknet_task(task_type, wallet_address)
        
        # Base 任务
        elif "base" in project_name:
            return await self._base_task(task_type, wallet_address)
        
        # Scroll 任务
        elif "scroll" in project_name:
            return await self._scroll_task(task_type, wallet_address)
        
        # Linea 任务
        elif "linea" in project_name:
            return await self._linea_task(task_type, wallet_address)
        
        # 默认任务（模拟）
        else:
            return await self._generic_task(task_type, wallet_address)
    
    async def _layerzero_task(self, task_type: str, wallet_address: str) -> Dict:
        """LayerZero 任务"""
        await asyncio.sleep(random.uniform(1, 3))  # 模拟网络延迟
        
        # 模拟跨链桥接操作
        if task_type == "bridge":
            return {
                "tx_hash": f"0x{''.join(random.choices('0123456789abcdef', k=64))}",
                "amount": random.uniform(0.01, 0.1),
                "gas_used": random.uniform(0.001, 0.005),
                "metadata": {"chain": "ethereum", "target_chain": "arbitrum"}
            }
        
        # 模拟其他操作
        return {
            "tx_hash": f"0x{''.join(random.choices('0123456789abcdef', k=64))}",
            "amount": 0,
            "gas_used": random.uniform(0.0005, 0.002),
            "metadata": {"action": task_type}
        }
    
    async def _zksync_task(self, task_type: str, wallet_address: str) -> Dict:
        """ZkSync 任务"""
        await asyncio.sleep(random.uniform(1, 2))
        
        if task_type == "swap":
            return {
                "tx_hash": f"0x{''.join(random.choices('0123456789abcdef', k=64))}",
                "amount": random.uniform(0.05, 0.2),
                "gas_used": random.uniform(0.0003, 0.001),
                "metadata": {"token_in": "ETH", "token_out": "USDC"}
            }
        
        return {
            "tx_hash": f"0x{''.join(random.choices('0123456789abcdef', k=64))}",
            "amount": 0,
            "gas_used": random.uniform(0.0002, 0.0008),
            "metadata": {"action": task_type}
        }
    
    async def _starknet_task(self, task_type: str, wallet_address: str) -> Dict:
        """Starknet 任务"""
        await asyncio.sleep(random.uniform(1.5, 3))
        
        return {
            "tx_hash": f"0x{''.join(random.choices('0123456789abcdef', k=64))}",
            "amount": random.uniform(0, 0.05),
            "gas_used": random.uniform(0.0001, 0.0005),
            "metadata": {"action": task_type, "chain": "starknet"}
        }
    
    async def _base_task(self, task_type: str, wallet_address: str) -> Dict:
        """Base 任务"""
        await asyncio.sleep(random.uniform(1, 2.5))
        
        return {
            "tx_hash": f"0x{''.join(random.choices('0123456789abcdef', k=64))}",
            "amount": random.uniform(0.02, 0.15),
            "gas_used": random.uniform(0.0002, 0.001),
            "metadata": {"action": task_type, "chain": "base"}
        }
    
    async def _scroll_task(self, task_type: str, wallet_address: str) -> Dict:
        """Scroll 任务"""
        await asyncio.sleep(random.uniform(1, 2))
        
        return {
            "tx_hash": f"0x{''.join(random.choices('0123456789abcdef', k=64))}",
            "amount": random.uniform(0.01, 0.1),
            "gas_used": random.uniform(0.0003, 0.0012),
            "metadata": {"action": task_type, "chain": "scroll"}
        }
    
    async def _linea_task(self, task_type: str, wallet_address: str) -> Dict:
        """Linea 任务"""
        await asyncio.sleep(random.uniform(1, 2))
        
        return {
            "tx_hash": f"0x{''.join(random.choices('0123456789abcdef', k=64))}",
            "amount": random.uniform(0.01, 0.08),
            "gas_used": random.uniform(0.0002, 0.0009),
            "metadata": {"action": task_type, "chain": "linea"}
        }
    
    async def _generic_task(self, task_type: str, wallet_address: str) -> Dict:
        """通用任务（模拟）"""
        await asyncio.sleep(random.uniform(0.5, 2))
        
        return {
            "tx_hash": f"0x{''.join(random.choices('0123456789abcdef', k=64))}",
            "amount": random.uniform(0, 0.05),
            "gas_used": random.uniform(0.0001, 0.0008),
            "metadata": {"action": task_type}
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
            
            # 并发执行多个任务类型
            tasks = []
            for task_type in task_types:
                task = asyncio.create_task(
                    self.executor.execute_task(project, task_type, wallet_address)
                )
                tasks.append(task)
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            return results
            
        finally:
            db.close()
    
    async def run_periodic_tasks(self):
        """运行周期性任务"""
        db = SessionLocal()
        try:
            active_projects = db.query(Project).filter(Project.status == "active").all()
            
            for project in active_projects:
                # 为每个项目执行任务
                wallet_address = "0x" + "".join(random.choices("0123456789abcdef", k=40))
                task_types = ["bridge", "swap", "stake"]
                
                await self.schedule_project_tasks(project.id, wallet_address, task_types)
                
        finally:
            db.close()

