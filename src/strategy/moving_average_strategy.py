from src.strategy.abstract_strategy import Strategy
from src.strategy.signal import Signal
from src.strategy.context import StrategyContext
import pandas as pd
from typing import Optional, Union, Any, Coroutine

class MovingAverageStrategy(Strategy):
    def __init__(self, fast_window=9, slow_window=21, interval_seconds=60.0):
        super().__init__(interval_seconds=interval_seconds)
        self.fast_window = fast_window
        self.slow_window = slow_window
        self.prices = []

    def generate_signal(self, context: Optional[StrategyContext] = None) -> Signal:
        """
        Simple MA Crossover strategy.
        In a real scenario, context would provide current data.
        """
        if not context or not context.market_data:
            return Signal.HOLD

        # Assume context.market_data is a list of prices or a dataframe
        # For simplicity, we just use a placeholder logic here
        last_price = context.market_data.get("last_price")
        if last_price:
            self.prices.append(last_price)
        
        if len(self.prices) < self.slow_window:
            return Signal.HOLD

        df = pd.DataFrame(self.prices, columns=["close"])
        df["fast_ma"] = df["close"].rolling(window=self.fast_window).mean()
        df["slow_ma"] = df["close"].rolling(window=self.slow_window).mean()

        if df["fast_ma"].iloc[-1] > df["slow_ma"].iloc[-1] and df["fast_ma"].iloc[-2] <= df["slow_ma"].iloc[-2]:
            return Signal.BUY
        elif df["fast_ma"].iloc[-1] < df["slow_ma"].iloc[-1] and df["fast_ma"].iloc[-2] >= df["slow_ma"].iloc[-2]:
            return Signal.SELL
        
        return Signal.HOLD
