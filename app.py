"""
x402 FastAPI 最小后端（Base Sepolia）
- 未付款：返回 402 + PAYMENT-REQUIRED header
- 已付款：放行返回 200
依赖：pip install x402 fastapi uvicorn
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# x402 官方包（PyPI: x402）
from x402.fastapi.middleware import require_payment
from x402.types import TokenAmount, TokenAsset, EIP712Domain

app = FastAPI()

# ===== CORS（Vercel 前端会用到）=====
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产建议改成你的 Vercel 域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== 环境变量（Railway Variables 里配）=====
PAY_TO = os.getenv("PAY_TO", "0x0000000000000000000000000000000000000000")
FACILITATOR_URL = os.getenv("FACILITATOR_URL", "https://x402.org/facilitator")  # 测试网默认 facilitator 
PRICE_USDC = os.getenv("PRICE_USDC", "10000")  # 0.01 USDC（USDC 6 位小数 -> 10000 = 0.01）
# Base Sepolia USDC（6 decimals）
USDC_BASE_SEPOLIA = os.getenv("USDC_BASE_SEPOLIA", "0x036CbD53842c5426634e7929541eC2318f3dCF7e")

# ===== 定义“可接受的付款要求”=====
# x402 常见 exact scheme（按文档/示例）
usdc_asset = TokenAsset(
    address=USDC_BASE_SEPOLIA,
    decimals=6,
    # USDC 常见 EIP712 域信息（很多实现用 name="USD Coin", version="2"）
    # 如果你遇到域不匹配，就按 USDC 合约实际值再调整（这是你要“边学边查”的点）
    eip712=EIP712Domain(name="USD Coin", version="2"),
)

price = TokenAmount(amount=PRICE_USDC, asset=usdc_asset)

# ===== 把 /api/pro 变成“需要付款的接口”=====
# 这行 middleware 会负责：
# - 未付款 → 402 + PAYMENT-REQUIRED
# - 客户端带 PAYMENT-SIGNATURE → 走 facilitator 验证/结算 → 通过则放行
app.middleware("http")(
    require_payment(
        path="/api/pro",
        pay_to_address=PAY_TO,
        price=price,
        description="Paid endpoint demo (x402 on Base Sepolia)",
        facilitator_url=FACILITATOR_URL,
    )
)

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/api/pro")
def pro():
    # 只有付款验证通过才会到这里
    return {"data": "✅ 你已完成 x402 付款验证，拿到付费内容了"}
