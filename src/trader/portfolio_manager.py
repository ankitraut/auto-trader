from src.database.db_manager import DatabaseManager
from src.database.models import Position, Trade, TradeType, TradeStatus
from datetime import datetime

class PortfolioManager:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def on_trade_executed(self, symbol, quantity, price, trade_type: TradeType, order_id):
        """Update positions and save trade record when an order is filled."""
        with self.db.get_session() as session:
            # 1. Save Trade Record
            trade = Trade(
                order_id=order_id,
                symbol=symbol,
                trade_type=trade_type,
                quantity=quantity,
                entry_price=price,
                status=TradeStatus.OPEN if trade_type == TradeType.BUY else TradeStatus.CLOSED,
                timestamp=datetime.utcnow()
            )
            session.add(trade)

            # 2. Update Position
            pos = session.query(Position).filter(Position.symbol == symbol).first()
            if trade_type == TradeType.BUY:
                if pos:
                    new_qty = pos.quantity + quantity
                    new_avg = ((pos.average_price * pos.quantity) + (price * quantity)) / new_qty
                    pos.quantity = new_qty
                    pos.average_price = new_avg
                else:
                    pos = Position(symbol=symbol, quantity=quantity, average_price=price)
                    session.add(pos)
            elif trade_type == TradeType.SELL:
                if pos:
                    # Calculate realized P/L if closing
                    realized_pnl = (price - pos.average_price) * quantity
                    pos.quantity -= quantity
                    if pos.quantity == 0:
                        pos.pnl += realized_pnl
                    # Update local trade record for closed position
                    # (In a more complex system, we'd link entry and exit trades)
            
            session.commit()

    def get_portfolio_summary(self):
        positions = self.db.get_open_positions()
        summary = []
        for p in positions:
            summary.append({
                "symbol": p.symbol,
                "qty": p.quantity,
                "avg_price": p.average_price,
                "pnl": p.pnl
            })
        return summary
