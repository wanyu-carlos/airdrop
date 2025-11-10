"""zkSync Swap交互模块 - 使用SyncSwap进行代币交换"""
from typing import Dict, Optional
from web3 import Web3
from web3.contract import Contract
import logging

from backend.core.transaction_manager import TransactionManager

logger = logging.getLogger(__name__)

# SyncSwap Router地址 (zkSync Era主网)
SYNC_SWAP_ROUTER_ADDRESS = "0x2da10A1e27bF85c3E49A69Ab09a07595E686312C"

# SyncSwap Router ABI (简化版，只包含swap函数)
SYNC_SWAP_ROUTER_ABI = [
    {
        "inputs": [
            {
                "components": [
                    {"internalType": "address", "name": "from", "type": "address"},
                    {"internalType": "address", "name": "to", "type": "address"},
                    {"internalType": "bool", "name": "stable", "type": "bool"}
                ],
                "internalType": "tuple[]",
                "name": "paths",
                "type": "tuple[]"
            },
            {"internalType": "uint256", "name": "amountIn", "type": "uint256"},
            {"internalType": "uint256", "name": "minAmountOut", "type": "uint256"}
        ],
        "name": "swap",
        "outputs": [{"internalType": "uint256", "name": "amountOut", "type": "uint256"}],
        "stateMutability": "payable",
        "type": "function"
    }
]

# zkSync Era上的代币地址
ZKSYNC_TOKENS = {
    "ETH": "0x000000000000000000000000000000000000800A",  # 原生ETH地址
    "USDC": "0x3355df6D4c9C3035724Fd0e3914dE96A5a83aaf4",
    "USDT": "0x493257fD37EDB34451f62EDf8D2a0C418852bA4C",
    "DAI": "0x4B9eb6c0b6ea15176BBF62841C6B2A158a0a5bBc"
}


async def perform_swap(
    provider: Web3,
    wallet: dict,
    task_params: Dict,
    tx_manager: TransactionManager
) -> Dict:
    """
    执行zkSync上的代币交换
    
    Args:
        provider: Web3 provider (zkSync网络)
        wallet: 钱包字典
        task_params: {
            "fromToken": "ETH",
            "toToken": "USDC",
            "amount": 0.001,  # ETH数量
            "slippage": 1  # 滑点百分比
        }
        tx_manager: 交易管理器
    
    Returns:
        {
            "success": bool,
            "tx_hash": str,
            "amount_in": float,
            "amount_out": float (如果成功),
            "error": str (如果失败)
        }
    """
    wallet_address = wallet["address"]
    from_token = task_params.get("fromToken", "ETH")
    to_token = task_params.get("toToken", "USDC")
    amount = float(task_params.get("amount", 0.001))
    slippage = float(task_params.get("slippage", 1))
    
    logger.info(
        f"[zkSync Swap] Wallet: {wallet_address} | "
        f"Swapping {amount} {from_token} to {to_token}"
    )
    
    try:
        # 获取代币地址
        from_token_address = ZKSYNC_TOKENS.get(from_token.upper())
        to_token_address = ZKSYNC_TOKENS.get(to_token.upper())
        
        if not from_token_address or not to_token_address:
            raise ValueError(f"Unsupported token pair: {from_token} -> {to_token}")
        
        # 创建合约实例
        router_contract = provider.eth.contract(
            address=Web3.to_checksum_address(SYNC_SWAP_ROUTER_ADDRESS),
            abi=SYNC_SWAP_ROUTER_ABI
        )
        
        # 转换金额为wei
        amount_in_wei = provider.to_wei(amount, "ether")
        
        # 计算最小输出量（简化处理，实际应该查询池子价格）
        # 这里使用固定滑点，实际应该调用getAmountOut或类似函数
        min_amount_out = 0  # 实际应用中应该计算
        
        # 构建路径
        paths = [{
            "from": Web3.to_checksum_address(from_token_address),
            "to": Web3.to_checksum_address(to_token_address),
            "stable": False  # 是否使用稳定币池
        }]
        
        # 编码函数调用
        swap_function = router_contract.functions.swap(
            paths,
            amount_in_wei,
            min_amount_out
        )
        
        # 构建交易参数
        tx_params = {
            "to": SYNC_SWAP_ROUTER_ADDRESS,
            "data": swap_function._encode_transaction_data(),
            "value": amount_in_wei if from_token.upper() == "ETH" else 0
        }
        
        # 发送交易
        result = await tx_manager.send_transaction(
            provider=provider,
            wallet=wallet,
            tx_params=tx_params,
            max_gwei=50  # zkSync通常gas较低
        )
        
        if result["success"]:
            logger.info(
                f"[zkSync Swap] Success! Wallet: {wallet_address} | "
                f"Tx: {result['tx_hash']}"
            )
            return {
                "success": True,
                "tx_hash": result["tx_hash"],
                "amount_in": amount,
                "gas_used": result.get("gas_used"),
                "gas_cost_eth": result.get("gas_cost_eth")
            }
        else:
            logger.error(
                f"[zkSync Swap] Failed! Wallet: {wallet_address} | "
                f"Error: {result.get('error')}"
            )
            return {
                "success": False,
                "error": result.get("error", "Unknown error")
            }
            
    except Exception as e:
        error_msg = str(e)
        logger.error(
            f"[zkSync Swap] Wallet: {wallet_address} | "
            f"Failed to perform swap. Error: {error_msg}"
        )
        return {
            "success": False,
            "error": error_msg
        }

