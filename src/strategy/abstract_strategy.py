"""Script implements abstract class for a strategy"""

from abc import ABC

from src.enums.trade_type import TradeType


class Strategy(ABC):
    """Strategy Abstract Class"""

    def generate_signal(self, **kwargs) -> TradeType:
        """Function generate buy/sell signals"""
        pass
