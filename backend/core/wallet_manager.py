"""钱包管理器 - 安全地加载和管理多个钱包实例"""
import os
from typing import List, Optional
from web3 import Web3
from eth_account import Account
import logging

logger = logging.getLogger(__name__)


class WalletManager:
    """钱包管理器"""
    
    def __init__(self):
        self.wallets: List[dict] = []
        self._load_wallets()
    
    def _load_wallets(self):
        """从环境变量加载钱包"""
        private_keys_str = os.getenv("PRIVATE_KEYS")
        
        if not private_keys_str:
            logger.warning("PRIVATE_KEYS environment variable not set. No wallets loaded.")
            return
        
        # 支持逗号分隔的私钥列表
        private_keys = [key.strip() for key in private_keys_str.split(",") if key.strip()]
        
        if not private_keys:
            logger.warning("No private keys found in PRIVATE_KEYS environment variable.")
            return
        
        # 也支持助记词（如果提供了MNEMONIC）
        mnemonic = os.getenv("MNEMONIC")
        if mnemonic:
            try:
                from mnemonic import Mnemonic
                from eth_account.hdaccount import generate_hd_account
                
                mnemo = Mnemonic("english")
                if not mnemo.check(mnemonic):
                    logger.error("Invalid mnemonic phrase.")
                else:
                    # 从助记词生成多个钱包（默认10个）
                    num_wallets = int(os.getenv("NUM_WALLETS", "10"))
                    for i in range(num_wallets):
                        account = generate_hd_account(mnemo.to_seed(mnemonic), account_path=f"m/44'/60'/0'/0/{i}")
                        private_keys.append(account[0].hex())
            except ImportError:
                logger.warning("mnemonic package not installed. Skipping mnemonic wallet generation.")
            except Exception as e:
                logger.error(f"Error generating wallets from mnemonic: {e}")
        
        # 创建钱包实例
        for idx, private_key in enumerate(private_keys):
            try:
                # 确保私钥格式正确
                if not private_key.startswith("0x"):
                    private_key = "0x" + private_key
                
                account = Account.from_key(private_key)
                wallet_address = account.address
                
                self.wallets.append({
                    "index": idx,
                    "address": wallet_address,
                    "private_key": private_key,
                    "account": account
                })
                
                logger.info(f"Loaded wallet {idx + 1}: {wallet_address}")
                
            except Exception as e:
                logger.error(f"Failed to load wallet at index {idx}: {e}")
        
        logger.info(f"Successfully loaded {len(self.wallets)} wallets.")
    
    def get_wallet(self, index: int) -> Optional[dict]:
        """根据索引获取钱包"""
        if 0 <= index < len(self.wallets):
            return self.wallets[index]
        return None
    
    def get_next_wallet(self, current_index: int = 0) -> Optional[dict]:
        """获取下一个钱包（循环）"""
        if not self.wallets:
            return None
        next_index = (current_index + 1) % len(self.wallets)
        return self.wallets[next_index]
    
    def get_wallet_by_address(self, address: str) -> Optional[dict]:
        """根据地址获取钱包"""
        address_lower = address.lower()
        for wallet in self.wallets:
            if wallet["address"].lower() == address_lower:
                return wallet
        return None
    
    def get_all_wallets(self) -> List[dict]:
        """获取所有钱包"""
        return self.wallets.copy()
    
    def count(self) -> int:
        """获取钱包数量"""
        return len(self.wallets)

