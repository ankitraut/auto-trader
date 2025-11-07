"""Enum class for Trade Mode"""

from enum import Enum, auto


class TradeMode(Enum):
    LIVE = auto()
    BACKTEST = auto()
    PAPER = auto()

    def __str__(self) -> str:
        return self.name
