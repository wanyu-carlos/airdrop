"""数据库模型"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from backend.config import settings
import os

Base = declarative_base()


class Project(Base):
    """项目表"""
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    chain = Column(String(50), nullable=False)  # ethereum, base, zksync, etc.
    status = Column(String(20), default="active")  # active, paused, completed
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Task(Base):
    """任务表"""
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, nullable=False, index=True)
    task_type = Column(String(50), nullable=False)  # bridge, swap, stake, etc.
    status = Column(String(20), default="pending")  # pending, running, completed, failed
    wallet_address = Column(String(100), nullable=False)
    transaction_hash = Column(String(100))
    amount = Column(Float)
    token_symbol = Column(String(20))
    gas_used = Column(Float)
    gas_price = Column(Float)
    error_message = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    task_metadata = Column(Text)  # JSON string for additional data


class Milestone(Base):
    """关键节点表"""
    __tablename__ = "milestones"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    status = Column(String(20), default="pending")  # pending, completed, skipped
    target_date = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)


class Profit(Base):
    """收益表"""
    __tablename__ = "profits"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, nullable=False, index=True)
    token_symbol = Column(String(20), nullable=False)
    amount = Column(Float, nullable=False)
    usd_value = Column(Float)
    source = Column(String(50))  # airdrop, reward, etc.
    transaction_hash = Column(String(100))
    recorded_at = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text)


class Wallet(Base):
    """钱包表"""
    __tablename__ = "wallets"
    
    id = Column(Integer, primary_key=True, index=True)
    address = Column(String(100), unique=True, nullable=False, index=True)
    chain = Column(String(50), nullable=False)
    balance = Column(Float, default=0.0)
    last_sync = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)


# 创建数据库引擎和会话
os.makedirs(os.path.dirname(settings.database_url.replace("sqlite:///", "")), exist_ok=True)
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """初始化数据库"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

