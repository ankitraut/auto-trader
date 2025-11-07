"""Signal Enum class"""

from enum import Enum, auto


class Signal(Enum):
    BUY = auto()
    SELL = auto()
    HOLD = auto()

    def __str__(self) -> str:
        return self.name
