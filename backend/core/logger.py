"""结构化日志系统"""
import logging
import os
from logging.handlers import RotatingFileHandler
from datetime import datetime
import json

# 创建logs目录
logs_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs")
os.makedirs(logs_dir, exist_ok=True)


class JSONFormatter(logging.Formatter):
    """JSON格式的日志格式化器"""
    
    def format(self, record):
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        # 添加异常信息
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # 添加额外字段
        if hasattr(record, "wallet_address"):
            log_data["wallet_address"] = record.wallet_address
        if hasattr(record, "tx_hash"):
            log_data["tx_hash"] = record.tx_hash
        if hasattr(record, "task_type"):
            log_data["task_type"] = record.task_type
        
        return json.dumps(log_data, ensure_ascii=False)


def setup_logger(name: str = "airdrop", level: str = "INFO") -> logging.Logger:
    """设置日志记录器"""
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # 避免重复添加handler
    if logger.handlers:
        return logger
    
    # 文件handler - 错误日志
    error_file = os.path.join(logs_dir, "error.log")
    error_handler = RotatingFileHandler(
        error_file,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding="utf-8"
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(JSONFormatter())
    
    # 文件handler - 所有日志
    combined_file = os.path.join(logs_dir, "combined.log")
    combined_handler = RotatingFileHandler(
        combined_file,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding="utf-8"
    )
    combined_handler.setLevel(logging.DEBUG)
    combined_handler.setFormatter(JSONFormatter())
    
    # 控制台handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
    # 控制台使用简单格式
    if os.getenv("NODE_ENV") != "production":
        console_formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
    else:
        console_formatter = JSONFormatter()
    
    console_handler.setFormatter(console_formatter)
    
    # 添加handlers
    logger.addHandler(error_handler)
    logger.addHandler(combined_handler)
    logger.addHandler(console_handler)
    
    return logger


# 创建默认logger
logger = setup_logger()

