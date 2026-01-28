from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum as SQLEnum, JSON
from sqlalchemy.orm import declarative_base
import enum

Base = declarative_base()

class TradeStatus(enum.Enum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    CANCELLED = "CANCELLED"

class TradeType(enum.Enum):
    BUY = "BUY"
    SELL = "SELL"

class Trade(Base):
    __tablename__ = "trades"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(String, unique=True, nullable=False)
    symbol = Column(String, nullable=False)
    trade_type = Column(SQLEnum(TradeType), nullable=False)
    quantity = Column(Integer, nullable=False)
    entry_price = Column(Float, nullable=False)
    exit_price = Column(Float, nullable=True)
    status = Column(SQLEnum(TradeStatus), default=TradeStatus.OPEN)
    timestamp = Column(DateTime, default=datetime.utcnow)
    exit_timestamp = Column(DateTime, nullable=True)
    pnl = Column(Float, default=0.0)
    tag = Column(String, nullable=True)

class Position(Base):
    __tablename__ = "positions"

    symbol = Column(String, primary_key=True)
    quantity = Column(Integer, nullable=False)
    average_price = Column(Float, nullable=False)
    last_price = Column(Float, nullable=True)
    pnl = Column(Float, default=0.0)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class AccountStats(Base):
    __tablename__ = "account_stats"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    total_capital = Column(Float, nullable=False)
    used_capital = Column(Float, nullable=False)
    free_capital = Column(Float, nullable=False)
    daily_pnl = Column(Float, default=0.0)
