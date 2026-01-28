import os
from sqlalchemy import create_all, create_engine
from sqlalchemy.orm import sessionmaker, Session
from src.database.models import Base, Trade, Position, AccountStats

class DatabaseManager:
    _instance = None

    def __new__(cls, db_path="trader.db"):
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
            cls._instance.engine = create_engine(f"sqlite:///{db_path}", echo=False)
            cls._instance.SessionLocal = sessionmaker(bind=cls._instance.engine)
            cls._instance._init_db()
        return cls._instance

    def _init_db(self):
        Base.metadata.create_all(self.engine)

    def get_session(self) -> Session:
        return self.SessionLocal()

    def save_trade(self, trade: Trade):
        with self.get_session() as session:
            session.add(trade)
            session.commit()

    def update_position(self, symbol, quantity, avg_price):
        with self.get_session() as session:
            pos = session.query(Position).filter(Position.symbol == symbol).first()
            if pos:
                pos.quantity = quantity
                pos.average_price = avg_price
            else:
                pos = Position(symbol=symbol, quantity=quantity, average_price=avg_price)
                session.add(pos)
            session.commit()

    def get_open_positions(self):
        with self.get_session() as session:
            return session.query(Position).filter(Position.quantity != 0).all()
