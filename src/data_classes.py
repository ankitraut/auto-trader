"""Script to hold dataclasses"""

from pydantic import BaseModel
import datetime

from src.enums.trade_type import TradeType


class Trade(BaseModel):
    """Trade Class"""

    time: datetime.datetime = datetime.datetime.now()
    type: TradeType
    instrument: str
    quantity: int


class TradingAccount(BaseModel):
    """Trading Account Details"""

    client_id: str
    capital: int

