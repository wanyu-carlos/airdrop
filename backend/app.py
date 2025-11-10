"""FastAPI 主应用"""
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import logging
import os
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from backend.config import settings
from backend.models import (
    Base, engine, get_db, Project, Task, Milestone, Profit, Wallet, init_db
)
from backend.tasks import AirdropTaskExecutor, TaskScheduler
from pydantic import BaseModel

# 配置日志
from backend.core.logger import setup_logger
logger = setup_logger("airdrop", os.getenv("LOG_LEVEL", "INFO"))

# 初始化数据库（如果不存在）
try:
    init_db()
    # 尝试初始化示例数据（如果数据库为空）
    from backend.init_data import init_sample_data
    from backend.models import SessionLocal, Project
    db = SessionLocal()
    if db.query(Project).count() == 0:
        init_sample_data()
    db.close()
except Exception as e:
    logger.warning(f"Database initialization warning: {e}")

# 创建 FastAPI 应用
app = FastAPI(title="Airdrop Automation API", version="1.0.0")

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化任务执行器和调度器
executor = AirdropTaskExecutor(
    rpc_url=settings.rpc_url,
    private_key=settings.wallet_private_key
)
scheduler = TaskScheduler(executor)

# 启动调度器
scheduler_instance = AsyncIOScheduler()
scheduler_instance.add_job(
    scheduler.run_periodic_tasks,
    trigger=IntervalTrigger(minutes=settings.task_interval_minutes),
    id="periodic_tasks",
    replace_existing=True
)
scheduler_instance.start()


# Pydantic 模型
class ProjectCreate(BaseModel):
    name: str
    chain: str
    description: Optional[str] = None


class TaskCreate(BaseModel):
    project_id: int
    task_type: str
    wallet_address: str


class MilestoneCreate(BaseModel):
    project_id: int
    name: str
    description: Optional[str] = None
    target_date: Optional[datetime] = None


class ProfitCreate(BaseModel):
    project_id: int
    token_symbol: str
    amount: float
    usd_value: Optional[float] = None
    source: Optional[str] = "airdrop"
    transaction_hash: Optional[str] = None
    notes: Optional[str] = None


@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


# 项目相关 API
@app.get("/api/projects", response_model=List[dict])
async def get_projects(db: Session = Depends(get_db)):
    """获取所有项目"""
    projects = db.query(Project).all()
    return [
        {
            "id": p.id,
            "name": p.name,
            "chain": p.chain,
            "status": p.status,
            "description": p.description,
            "created_at": p.created_at.isoformat() if p.created_at else None,
            "updated_at": p.updated_at.isoformat() if p.updated_at else None,
        }
        for p in projects
    ]


@app.post("/api/projects", response_model=dict)
async def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """创建新项目"""
    db_project = Project(**project.dict())
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return {
        "id": db_project.id,
        "name": db_project.name,
        "chain": db_project.chain,
        "status": db_project.status,
    }


@app.get("/api/projects/{project_id}", response_model=dict)
async def get_project(project_id: int, db: Session = Depends(get_db)):
    """获取单个项目详情"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # 获取项目统计
    tasks = db.query(Task).filter(Task.project_id == project_id).all()
    profits = db.query(Profit).filter(Profit.project_id == project_id).all()
    milestones = db.query(Milestone).filter(Milestone.project_id == project_id).all()
    
    total_profit = sum(p.usd_value or 0 for p in profits)
    completed_tasks = len([t for t in tasks if t.status == "completed"])
    
    return {
        "id": project.id,
        "name": project.name,
        "chain": project.chain,
        "status": project.status,
        "description": project.description,
        "stats": {
            "total_tasks": len(tasks),
            "completed_tasks": completed_tasks,
            "total_profit_usd": total_profit,
            "milestones_count": len(milestones),
        },
        "created_at": project.created_at.isoformat() if project.created_at else None,
    }


# 任务相关 API
@app.get("/api/tasks", response_model=List[dict])
async def get_tasks(
    project_id: Optional[int] = None,
    status: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """获取任务列表"""
    query = db.query(Task)
    
    if project_id:
        query = query.filter(Task.project_id == project_id)
    if status:
        query = query.filter(Task.status == status)
    
    tasks = query.order_by(Task.created_at.desc()).limit(limit).all()
    
    return [
        {
            "id": t.id,
            "project_id": t.project_id,
            "task_type": t.task_type,
            "status": t.status,
            "wallet_address": t.wallet_address,
            "transaction_hash": t.transaction_hash,
            "amount": t.amount,
            "gas_used": t.gas_used,
            "error_message": t.error_message,
            "created_at": t.created_at.isoformat() if t.created_at else None,
            "completed_at": t.completed_at.isoformat() if t.completed_at else None,
        }
        for t in tasks
    ]


@app.post("/api/tasks", response_model=dict)
async def create_task(task: TaskCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """创建并执行任务"""
    project = db.query(Project).filter(Project.id == task.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # 异步执行任务
    result = await executor.execute_task(project, task.task_type, task.wallet_address)
    return result


# 收益相关 API
@app.get("/api/profits", response_model=List[dict])
async def get_profits(
    project_id: Optional[int] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """获取收益列表"""
    query = db.query(Profit)
    
    if project_id:
        query = query.filter(Profit.project_id == project_id)
    
    profits = query.order_by(Profit.recorded_at.desc()).limit(limit).all()
    
    return [
        {
            "id": p.id,
            "project_id": p.project_id,
            "token_symbol": p.token_symbol,
            "amount": p.amount,
            "usd_value": p.usd_value,
            "source": p.source,
            "transaction_hash": p.transaction_hash,
            "recorded_at": p.recorded_at.isoformat() if p.recorded_at else None,
            "notes": p.notes,
        }
        for p in profits
    ]


@app.post("/api/profits", response_model=dict)
async def create_profit(profit: ProfitCreate, db: Session = Depends(get_db)):
    """记录收益"""
    db_profit = Profit(**profit.dict())
    db.add(db_profit)
    db.commit()
    db.refresh(db_profit)
    return {
        "id": db_profit.id,
        "project_id": db_profit.project_id,
        "token_symbol": db_profit.token_symbol,
        "amount": db_profit.amount,
        "usd_value": db_profit.usd_value,
    }


@app.get("/api/profits/summary", response_model=dict)
async def get_profit_summary(db: Session = Depends(get_db)):
    """获取收益汇总"""
    profits = db.query(Profit).all()
    
    total_usd = sum(p.usd_value or 0 for p in profits)
    
    by_project = {}
    by_token = {}
    
    for p in profits:
        # 按项目统计
        if p.project_id not in by_project:
            by_project[p.project_id] = {"usd_value": 0, "count": 0}
        by_project[p.project_id]["usd_value"] += p.usd_value or 0
        by_project[p.project_id]["count"] += 1
        
        # 按代币统计
        if p.token_symbol not in by_token:
            by_token[p.token_symbol] = {"amount": 0, "usd_value": 0}
        by_token[p.token_symbol]["amount"] += p.amount
        by_token[p.token_symbol]["usd_value"] += p.usd_value or 0
    
    return {
        "total_usd": total_usd,
        "by_project": by_project,
        "by_token": by_token,
        "total_records": len(profits),
    }


# 里程碑相关 API
@app.get("/api/milestones", response_model=List[dict])
async def get_milestones(
    project_id: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取里程碑列表"""
    query = db.query(Milestone)
    
    if project_id:
        query = query.filter(Milestone.project_id == project_id)
    if status:
        query = query.filter(Milestone.status == status)
    
    milestones = query.order_by(Milestone.created_at.desc()).all()
    
    return [
        {
            "id": m.id,
            "project_id": m.project_id,
            "name": m.name,
            "description": m.description,
            "status": m.status,
            "target_date": m.target_date.isoformat() if m.target_date else None,
            "completed_at": m.completed_at.isoformat() if m.completed_at else None,
            "created_at": m.created_at.isoformat() if m.created_at else None,
        }
        for m in milestones
    ]


@app.post("/api/milestones", response_model=dict)
async def create_milestone(milestone: MilestoneCreate, db: Session = Depends(get_db)):
    """创建里程碑"""
    db_milestone = Milestone(**milestone.dict())
    db.add(db_milestone)
    db.commit()
    db.refresh(db_milestone)
    return {
        "id": db_milestone.id,
        "project_id": db_milestone.project_id,
        "name": db_milestone.name,
        "status": db_milestone.status,
    }


@app.patch("/api/milestones/{milestone_id}/complete", response_model=dict)
async def complete_milestone(milestone_id: int, db: Session = Depends(get_db)):
    """完成里程碑"""
    milestone = db.query(Milestone).filter(Milestone.id == milestone_id).first()
    if not milestone:
        raise HTTPException(status_code=404, detail="Milestone not found")
    
    milestone.status = "completed"
    milestone.completed_at = datetime.utcnow()
    db.commit()
    db.refresh(milestone)
    
    return {
        "id": milestone.id,
        "status": milestone.status,
        "completed_at": milestone.completed_at.isoformat(),
    }


@app.get("/api/stats", response_model=dict)
async def get_stats(db: Session = Depends(get_db)):
    """获取总体统计"""
    projects = db.query(Project).all()
    tasks = db.query(Task).all()
    profits = db.query(Profit).all()
    milestones = db.query(Milestone).all()
    
    return {
        "total_projects": len(projects),
        "active_projects": len([p for p in projects if p.status == "active"]),
        "total_tasks": len(tasks),
        "completed_tasks": len([t for t in tasks if t.status == "completed"]),
        "failed_tasks": len([t for t in tasks if t.status == "failed"]),
        "total_profit_usd": sum(p.usd_value or 0 for p in profits),
        "total_milestones": len(milestones),
        "completed_milestones": len([m for m in milestones if m.status == "completed"]),
    }


# 静态文件服务（前端）- 放在最后以确保 API 路由优先
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend", "build")
if os.path.exists(frontend_path):
    # 静态资源（JS, CSS, 图片等）
    static_path = os.path.join(frontend_path, "static")
    if os.path.exists(static_path):
        app.mount("/static", StaticFiles(directory=static_path), name="static")
    
    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        """服务前端页面（支持客户端路由）"""
        # 尝试返回请求的文件
        file_path = os.path.join(frontend_path, full_path)
        if os.path.exists(file_path) and os.path.isfile(file_path):
            return FileResponse(file_path)
        
        # 否则返回 index.html（用于客户端路由）
        index_path = os.path.join(frontend_path, "index.html")
        if os.path.exists(index_path):
            return FileResponse(index_path)
        return {"message": "Frontend not found", "version": "1.0.0"}
else:
    @app.get("/")
    async def root():
        """根路径"""
        return {"message": "Airdrop Automation API", "version": "1.0.0", "frontend": "not built"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )

