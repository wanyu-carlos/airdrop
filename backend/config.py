"""配置文件"""
import os
from pydantic_settings import BaseSettings
from typing import Optional, List


class Settings(BaseSettings):
    """应用配置"""
    # 数据库配置
    database_url: str = "sqlite:///./database/airdrop.db"
    
    # API 配置
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # 钱包配置（兼容旧配置，推荐使用环境变量PRIVATE_KEYS）
    wallet_private_key: Optional[str] = None
    private_keys: Optional[str] = None  # 逗号分隔的私钥列表
    mnemonic: Optional[str] = None  # 助记词（可选）
    num_wallets: int = 10  # 从助记词生成的钱包数量
    
    # RPC配置（推荐使用环境变量，如RPC_URL_ETHEREUM, RPC_URL_ZKSYNC_ERA等）
    rpc_url: Optional[str] = None  # 旧配置，用于兼容
    rpc_url_ethereum: Optional[str] = None
    rpc_url_zksync_era: Optional[str] = None
    rpc_url_arbitrum: Optional[str] = None
    rpc_url_base: Optional[str] = None
    rpc_url_scroll: Optional[str] = None
    rpc_url_linea: Optional[str] = None
    rpc_url_optimism: Optional[str] = None
    rpc_url_polygon: Optional[str] = None
    
    # 其他配置
    etherscan_api_key: Optional[str] = None
    
    # 任务配置
    task_interval_minutes: int = 60
    max_concurrent_tasks: int = 5
    max_gwei: float = 50  # 最大gas price (Gwei)
    transaction_retries: int = 3
    retry_delay_seconds: int = 5
    
    # 延迟配置（秒）
    delay_between_tasks_min: int = 60
    delay_between_tasks_max: int = 300
    delay_between_wallets_min: int = 1800
    delay_between_wallets_max: int = 3600
    
    # CORS 配置
    cors_origins: List[str] = ["*"]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

