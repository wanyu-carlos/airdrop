"""配置文件"""
import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置"""
    # 数据库配置
    database_url: str = "sqlite:///./database/airdrop.db"
    
    # API 配置
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # 空投配置
    wallet_private_key: Optional[str] = None
    rpc_url: Optional[str] = None
    etherscan_api_key: Optional[str] = None
    
    # 任务配置
    task_interval_minutes: int = 60
    max_concurrent_tasks: int = 5
    
    # CORS 配置
    cors_origins: list = ["*"]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

