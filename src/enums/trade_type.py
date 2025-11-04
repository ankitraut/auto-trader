"""Enum class for Trade signals"""

from enum import Enum


class TradeType(Enum):
    """Trade type class"""

    BUY = 1
    SELL = 2
    HOLD = 3
