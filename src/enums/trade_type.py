from enum import Enum

class TraderType(Enum):
    PAPER = "PAPER"
    LIVE = "LIVE"

class TradeType(Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"
