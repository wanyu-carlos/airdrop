"""网络配置管理器"""
import os
from typing import Dict, Optional
from web3 import Web3
from web3.providers import HTTPProvider
import logging

logger = logging.getLogger(__name__)


class NetworkConfig:
    """网络配置管理器"""
    
    # 预定义的网络配置
    NETWORKS = {
        "ethereum": {
            "chain_id": 1,
            "rpc_env_var": "RPC_URL_ETHEREUM",
            "explorer": "https://etherscan.io/tx/",
            "default_rpc": "https://eth.llamarpc.com"
        },
        "zksync": {
            "chain_id": 324,
            "rpc_env_var": "RPC_URL_ZKSYNC_ERA",
            "explorer": "https://explorer.zksync.io/tx/",
            "default_rpc": "https://mainnet.era.zksync.io"
        },
        "arbitrum": {
            "chain_id": 42161,
            "rpc_env_var": "RPC_URL_ARBITRUM",
            "explorer": "https://arbiscan.io/tx/",
            "default_rpc": "https://arb1.arbitrum.io/rpc"
        },
        "base": {
            "chain_id": 8453,
            "rpc_env_var": "RPC_URL_BASE",
            "explorer": "https://basescan.org/tx/",
            "default_rpc": "https://mainnet.base.org"
        },
        "scroll": {
            "chain_id": 534352,
            "rpc_env_var": "RPC_URL_SCROLL",
            "explorer": "https://scrollscan.com/tx/",
            "default_rpc": "https://rpc.scroll.io"
        },
        "linea": {
            "chain_id": 59144,
            "rpc_env_var": "RPC_URL_LINEA",
            "explorer": "https://lineascan.build/tx/",
            "default_rpc": "https://rpc.linea.build"
        },
        "optimism": {
            "chain_id": 10,
            "rpc_env_var": "RPC_URL_OPTIMISM",
            "explorer": "https://optimistic.etherscan.io/tx/",
            "default_rpc": "https://mainnet.optimism.io"
        },
        "polygon": {
            "chain_id": 137,
            "rpc_env_var": "RPC_URL_POLYGON",
            "explorer": "https://polygonscan.com/tx/",
            "default_rpc": "https://polygon-rpc.com"
        }
    }
    
    def __init__(self):
        self.providers: Dict[str, Web3] = {}
        self._initialize_providers()
    
    def _initialize_providers(self):
        """初始化所有网络的provider"""
        for network_name, config in self.NETWORKS.items():
            rpc_url = os.getenv(config["rpc_env_var"], config.get("default_rpc"))
            
            if not rpc_url:
                logger.warning(f"RPC URL not set for {network_name}. Skipping.")
                continue
            
            try:
                provider = HTTPProvider(rpc_url)
                w3 = Web3(provider)
                
                # 测试连接
                if w3.is_connected():
                    self.providers[network_name] = w3
                    logger.info(f"Connected to {network_name} network (Chain ID: {config['chain_id']})")
                else:
                    logger.warning(f"Failed to connect to {network_name} network")
            except Exception as e:
                logger.error(f"Error initializing {network_name} provider: {e}")
    
    def get_provider(self, network_name: str) -> Optional[Web3]:
        """获取指定网络的provider"""
        return self.providers.get(network_name)
    
    def get_chain_id(self, network_name: str) -> Optional[int]:
        """获取指定网络的chain ID"""
        config = self.NETWORKS.get(network_name)
        return config["chain_id"] if config else None
    
    def get_explorer_url(self, network_name: str, tx_hash: str) -> Optional[str]:
        """获取交易浏览器URL"""
        config = self.NETWORKS.get(network_name)
        if config:
            return config["explorer"] + tx_hash
        return None
    
    def list_networks(self) -> list:
        """列出所有已配置的网络"""
        return list(self.providers.keys())

