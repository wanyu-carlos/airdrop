"""交易管理器 - 处理交易发送、确认和重试"""
import asyncio
from typing import Dict, Optional
from web3 import Web3
from web3.types import TxParams, TxReceipt
from eth_account import Account
import logging
import time

logger = logging.getLogger(__name__)


class TransactionManager:
    """交易管理器"""
    
    def __init__(self, max_retries: int = 3, retry_delay: int = 5):
        self.max_retries = max_retries
        self.retry_delay = retry_delay
    
    async def send_transaction(
        self,
        provider: Web3,
        wallet: dict,
        tx_params: Dict,
        max_gwei: Optional[float] = None
    ) -> Dict:
        """
        发送交易并等待确认
        
        Args:
            provider: Web3 provider实例
            wallet: 钱包字典，包含account和address
            tx_params: 交易参数 (to, data, value等)
            max_gwei: 最大gas price (Gwei)，如果超过则等待
        
        Returns:
            {
                "success": bool,
                "tx_hash": str (如果成功),
                "receipt": TxReceipt (如果成功),
                "error": str (如果失败)
            }
        """
        account = wallet["account"]
        wallet_address = wallet["address"]
        
        for attempt in range(1, self.max_retries + 1):
            try:
                # 检查gas price
                if max_gwei:
                    fee_data = provider.eth.fee_history(1, "latest")
                    if fee_data and fee_data["baseFeePerGas"]:
                        current_gwei = provider.from_wei(fee_data["baseFeePerGas"][0], "gwei")
                        if current_gwei > max_gwei:
                            logger.warning(
                                f"Gas price {current_gwei:.2f} Gwei exceeds max {max_gwei} Gwei. "
                                f"Waiting for lower gas price..."
                            )
                            await asyncio.sleep(60)  # 等待1分钟
                            continue
                
                # 获取nonce
                nonce = provider.eth.get_transaction_count(wallet_address, "pending")
                
                # 估算gas
                try:
                    estimated_gas = provider.eth.estimate_gas({
                        "to": tx_params.get("to"),
                        "from": wallet_address,
                        "data": tx_params.get("data", "0x"),
                        "value": tx_params.get("value", 0)
                    })
                    # 增加20%的gas buffer
                    gas_limit = int(estimated_gas * 1.2)
                except Exception as e:
                    logger.warning(f"Gas estimation failed: {e}. Using default gas limit.")
                    gas_limit = 500000  # 默认gas limit
                
                # 获取当前gas price
                fee_data = provider.eth.fee_history(1, "latest")
                if fee_data and fee_data["baseFeePerGas"]:
                    base_fee = fee_data["baseFeePerGas"][0]
                    # 使用EIP-1559格式
                    max_priority_fee = provider.to_wei(2, "gwei")  # 2 Gwei priority fee
                    max_fee_per_gas = base_fee * 2 + max_priority_fee
                else:
                    # 回退到legacy gas price
                    gas_price = provider.eth.gas_price
                    max_fee_per_gas = gas_price
                    max_priority_fee = provider.to_wei(1, "gwei")
                
                # 构建交易
                transaction: TxParams = {
                    "to": tx_params.get("to"),
                    "from": wallet_address,
                    "nonce": nonce,
                    "gas": gas_limit,
                    "maxFeePerGas": max_fee_per_gas,
                    "maxPriorityFeePerGas": max_priority_fee,
                    "data": tx_params.get("data", "0x"),
                    "value": tx_params.get("value", 0),
                    "chainId": provider.eth.chain_id
                }
                
                logger.info(
                    f"[Attempt {attempt}/{self.max_retries}] Wallet {wallet_address}: "
                    f"Preparing transaction with nonce {nonce}, gas {gas_limit}"
                )
                
                # 签名并发送交易
                signed_txn = account.sign_transaction(transaction)
                tx_hash = provider.eth.send_raw_transaction(signed_txn.rawTransaction)
                
                logger.info(f"Transaction sent. Hash: {tx_hash.hex()}. Waiting for confirmation...")
                
                # 等待交易确认
                receipt = provider.eth.wait_for_transaction_receipt(tx_hash, timeout=300)
                
                if receipt.status == 1:
                    gas_used = receipt.gasUsed
                    gas_price_used = receipt.effectiveGasPrice if hasattr(receipt, 'effectiveGasPrice') else max_fee_per_gas
                    gas_cost_eth = gas_used * gas_price_used / 10**18
                    
                    logger.info(
                        f"Transaction successful! Block: {receipt.blockNumber}. "
                        f"Gas used: {gas_used}. Cost: {gas_cost_eth:.6f} ETH"
                    )
                    
                    return {
                        "success": True,
                        "tx_hash": tx_hash.hex(),
                        "receipt": receipt,
                        "gas_used": gas_used,
                        "gas_cost_eth": float(gas_cost_eth)
                    }
                else:
                    logger.error(f"Transaction failed! Hash: {tx_hash.hex()}. Status: 0.")
                    return {
                        "success": False,
                        "error": "Transaction reverted by EVM",
                        "tx_hash": tx_hash.hex()
                    }
                    
            except Exception as e:
                error_msg = str(e)
                logger.error(
                    f"[Attempt {attempt}/{self.max_retries}] Wallet {wallet_address}: "
                    f"Transaction failed. Error: {error_msg}"
                )
                
                if attempt == self.max_retries:
                    return {
                        "success": False,
                        "error": error_msg
                    }
                
                # 等待后重试
                await asyncio.sleep(self.retry_delay)
        
        return {
            "success": False,
            "error": f"All {self.max_retries} attempts failed"
        }
    
    async def check_transaction_status(
        self,
        provider: Web3,
        tx_hash: str
    ) -> Optional[Dict]:
        """检查交易状态"""
        try:
            receipt = provider.eth.get_transaction_receipt(tx_hash)
            return {
                "status": receipt.status,
                "block_number": receipt.blockNumber,
                "gas_used": receipt.gasUsed
            }
        except Exception:
            return None

