"""Script implements abstract class for a strategy"""

from abc import ABC, abstractmethod
from typing import Any, Optional, Union, Coroutine

from src.strategy.signal import Signal
from src.strategy.context import StrategyContext


class Strategy(ABC):
    """
    Abstract strategy interface compatible with the Trader.

    - interval_seconds: how often Trader will call generate_signal in live mode.
    - generate_signal: returns Signal (BUY/SELL/HOLD). May be sync or async.
    - Context object is provided to supply market data, position, capital and mode.
    - Optional lifecycle hooks: on_start, on_stop, on_order_filled.
    """


    def __init__(self, interval_seconds: float = 60.0) -> None:
        self.interval_seconds:float = interval_seconds
        self.name: str = self.__class__.__name__

    @abstractmethod
    def generate_signal(self, context: Optional[StrategyContext]=None) -> Union[Signal, Coroutine[Any, Any, Signal]]:
        """
        Produce a trading signal.

        Implementations may be synchronous (return Signal) or asynchronous
        (async def returning Signal). The Trader handles both cases.

        The optional `context` provides market data and run-time info and
        should be used by both live and backtest environments.
        """
        raise NotImplementedError

    def on_start(self, context: Optional[StrategyContext] = None) -> None:
        """Optional hook called when the strategy is started (live/backtest)."""
        return None

    def on_stop(self, context: Optional[StrategyContext] = None) -> None:
        """Optional hook called when the strategy is stopped."""
        return None

    def on_order_filled(self, order: dict, context: Optional[StrategyContext] = None) -> None:
        """
        Optional hook called when an order is filled. `order` structure is broker-dependent.
        """
        return None
