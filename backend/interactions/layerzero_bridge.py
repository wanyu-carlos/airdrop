"""LayerZero Bridge交互模块 - 使用Stargate进行跨链桥接"""
from typing import Dict, Optional
from web3 import Web3
from web3.contract import Contract
import logging

from backend.core.transaction_manager import TransactionManager

logger = logging.getLogger(__name__)

# Stargate Router地址 (不同链不同)
STARGATE_ROUTERS = {
    "ethereum": "0x8731d54E9D02c286767d56ac03e8037C07e01e98",
    "arbitrum": "0x53Bf833A5d6c4ddA888F69c22C88C9f356a41614",
    "optimism": "0xB0D502E938ed5f4df2E681fE6E419ff29631d62b",
    "base": "0x45f1A95A4D3f3836523F5c83673C797f4d4d263B",
    "polygon": "0x45A01E4e04F14f7A4a6702c74187c5F6222033cd"
}

# Stargate Router ABI (简化版)
STARGATE_ROUTER_ABI = [
    {
        "inputs": [
            {"internalType": "uint16", "name": "_dstChainId", "type": "uint16"},
            {"internalType": "uint256", "name": "_srcPoolId", "type": "uint256"},
            {"internalType": "uint256", "name": "_dstPoolId", "type": "uint256"},
            {"internalType": "address payable", "name": "_refundAddress", "type": "address"},
            {"internalType": "uint256", "name": "_amountLD", "type": "uint256"},
            {"internalType": "uint256", "name": "_minAmountLD", "type": "uint256"},
            {"internalType": "bytes", "name": "_lzTxParams", "type": "bytes"},
            {"internalType": "bytes", "name": "_to", "type": "bytes"},
            {"internalType": "bytes", "name": "_payload", "type": "bytes"}
        ],
        "name": "swap",
        "outputs": [],
        "stateMutability": "payable",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "uint16", "name": "_dstChainId", "type": "uint16"},
            {"internalType": "uint8", "name": "_functionType", "type": "uint8"},
            {"internalType": "bytes", "name": "_toAddress", "type": "bytes"},
            {"internalType": "bytes", "name": "_transferAndCallPayload", "type": "bytes"},
            {
                "components": [
                    {"internalType": "uint256", "name": "dstGasForCall", "type": "uint256"},
                    {"internalType": "uint256", "name": "dstNativeAmount", "type": "uint256"},
                    {"internalType": "bytes", "name": "dstNativeAddr", "type": "bytes"}
                ],
                "internalType": "struct IStargateRouter.lzTxObj",
                "name": "_lzTxParams",
                "type": "tuple"
            }
        ],
        "name": "quoteLayerZeroFee",
        "outputs": [
            {"internalType": "uint256", "name": "nativeFee", "type": "uint256"},
            {"internalType": "uint256", "name": "zroFee", "type": "uint256"}
        ],
        "stateMutability": "view",
        "type": "function"
    }
]

# Stargate Chain IDs
STARGATE_CHAIN_IDS = {
    "ethereum": 101,
    "arbitrum": 110,
    "optimism": 111,
    "base": 184,
    "polygon": 109
}

# Stargate Pool IDs (ETH池)
STARGATE_POOL_IDS = {
    "ETH": 13,
    "USDC": 1,
    "USDT": 2
}


async def perform_bridge(
    from_provider: Web3,
    to_provider: Optional[Web3],
    wallet: dict,
    task_params: Dict,
    tx_manager: TransactionManager
) -> Dict:
    """
    执行LayerZero跨链桥接
    
    Args:
        from_provider: 源链的Web3 provider
        to_provider: 目标链的Web3 provider (可选，用于查询)
        wallet: 钱包字典
        task_params: {
            "fromChain": "arbitrum",
            "toChain": "ethereum",
            "token": "ETH",
            "amount": 0.001
        }
        tx_manager: 交易管理器
    
    Returns:
        {
            "success": bool,
            "tx_hash": str,
            "amount": float,
            "error": str (如果失败)
        }
    """
    wallet_address = wallet["address"]
    from_chain = task_params.get("fromChain", "arbitrum")
    to_chain = task_params.get("toChain", "ethereum")
    token = task_params.get("token", "ETH")
    amount = float(task_params.get("amount", 0.001))
    
    logger.info(
        f"[LayerZero Bridge] Wallet: {wallet_address} | "
        f"Bridging {amount} {token} from {from_chain} to {to_chain}"
    )
    
    try:
        # 获取链ID和池ID
        from_chain_id = STARGATE_CHAIN_IDS.get(from_chain)
        to_chain_id = STARGATE_CHAIN_IDS.get(to_chain)
        pool_id = STARGATE_POOL_IDS.get(token.upper())
        
        if not from_chain_id or not to_chain_id or not pool_id:
            raise ValueError(
                f"Invalid chain or token: from={from_chain}, to={to_chain}, token={token}"
            )
        
        # 获取Stargate Router地址
        router_address = STARGATE_ROUTERS.get(from_chain)
        if not router_address:
            raise ValueError(f"Stargate router not configured for chain: {from_chain}")
        
        # 创建合约实例
        router_contract = from_provider.eth.contract(
            address=Web3.to_checksum_address(router_address),
            abi=STARGATE_ROUTER_ABI
        )
        
        # 转换金额
        amount_ld = from_provider.to_wei(amount, "ether")
        min_amount_ld = int(amount_ld * 99 / 100)  # 1% 滑点
        
        # 查询LayerZero费用
        try:
            lz_fee_result = router_contract.functions.quoteLayerZeroFee(
                to_chain_id,
                1,  # functionType for swap
                wallet_address.encode(),
                b"",
                (0, 0, b"")  # lzTxParams: (dstGasForCall, dstNativeAmount, dstNativeAddr)
            ).call()
            
            native_fee = lz_fee_result[0]
            logger.info(f"Quoted LayerZero Fee: {from_provider.from_wei(native_fee, 'ether')} ETH")
        except Exception as e:
            logger.warning(f"Failed to quote LayerZero fee: {e}. Using estimated fee.")
            # 估算费用（通常0.001-0.005 ETH）
            native_fee = from_provider.to_wei(0.002, "ether")
        
        # 构建lzTxParams (空字节，使用默认值)
        lz_tx_params = b""
        
        # 编码目标地址
        to_address_bytes = wallet_address.encode()
        
        # 构建交易
        swap_function = router_contract.functions.swap(
            to_chain_id,
            pool_id,
            pool_id,
            wallet_address,
            amount_ld,
            min_amount_ld,
            lz_tx_params,
            to_address_bytes,
            b""  # payload
        )
        
        # 计算总value (如果是ETH，需要包含amount + fee)
        total_value = amount_ld + native_fee if token.upper() == "ETH" else native_fee
        
        # 构建交易参数
        tx_params = {
            "to": router_address,
            "data": swap_function._encode_transaction_data(),
            "value": total_value
        }
        
        # 发送交易
        result = await tx_manager.send_transaction(
            provider=from_provider,
            wallet=wallet,
            tx_params=tx_params,
            max_gwei=30  # 跨链通常gas较高
        )
        
        if result["success"]:
            logger.info(
                f"[LayerZero Bridge] Success! Wallet: {wallet_address} | "
                f"Tx: {result['tx_hash']}"
            )
            return {
                "success": True,
                "tx_hash": result["tx_hash"],
                "amount": amount,
                "gas_used": result.get("gas_used"),
                "gas_cost_eth": result.get("gas_cost_eth")
            }
        else:
            logger.error(
                f"[LayerZero Bridge] Failed! Wallet: {wallet_address} | "
                f"Error: {result.get('error')}"
            )
            return {
                "success": False,
                "error": result.get("error", "Unknown error")
            }
            
    except Exception as e:
        error_msg = str(e)
        logger.error(
            f"[LayerZero Bridge] Wallet: {wallet_address} | "
            f"Failed to perform bridge. Error: {error_msg}"
        )
        return {
            "success": False,
            "error": error_msg
        }

