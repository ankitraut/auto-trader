from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, Optional

from src.strategy.signal import Signal
from src.trader.mode import TradeMode


@dataclass
class StrategyContext:
    """Context class for strategy execution"""
    timestamp: Optional[datetime] = None
    market_data: Optional[Dict[str, Any]] = None
    position: Optional[Dict[str, Any]] = None
    capital: Optional[float] = None
    mode: TradeMode = TradeMode.PAPER
    extra: Optional[Dict[str, Any]] = None