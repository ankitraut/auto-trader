"""Script implements a trader class"""

from typing import Optional
import asyncio
import inspect

from src.enums.trade_type import TraderType
from src.strategy.abstract_strategy import Strategy
from src.logging_config import get_logger
from src.trader.kite_broker import KiteBroker
from src.trader.portfolio_manager import PortfolioManager
from src.database.db_manager import DatabaseManager


class Trader:
    """Trader Class"""

    def __init__(
        self,
        capital: int,
        strategy: Strategy,
        broker: KiteBroker,
        db_path: str = "trader.db",
        trader_type: Optional[TraderType] = TraderType.PAPER,
        name: str = "AutoTrader",
    ) -> None:
        """Constructor Method"""
        self.capital = capital
        self.strategy = strategy
        self.broker = broker
        self.trader_type = trader_type
        self.name = name

        # DB and Portfolio Setup
        self.db = DatabaseManager(db_path)
        self.portfolio = PortfolioManager(self.db)

        # Runtime scheduler fields
        self._task: Optional[asyncio.Task] = None
        self._stop_event: Optional[asyncio.Event] = None
        self._run_lock: Optional[asyncio.Lock] = None

        # Logging setup
        self.logger = get_logger(self.name)

    async def _call_strategy(self) -> None:
        """Call strategy.generate_signal; await if coroutine, else run in executor."""
        if not hasattr(self.strategy, "generate_signal"):
            raise AttributeError("Strategy must implement generate_signal method")

        method = getattr(self.strategy, "generate_signal")
        try:
            self.logger.debug("Calling strategy.generate_signal")
            
            # Prepare context
            from src.strategy.context import StrategyContext
            context = StrategyContext(
                market_data={}, # This should be populated with live data from broker
                capital=self.capital,
                positions=self.portfolio.get_portfolio_summary()
            )

            if inspect.iscoroutinefunction(method):
                signal = await method(context)
            else:
                loop = asyncio.get_running_loop()
                signal = await loop.run_in_executor(None, method, context)
            
            self.logger.info(f"Strategy generated signal: {signal}")
            # Handle signal (Place orders)
            if signal != "HOLD":
                # order = self.broker.place_order(...)
                # self.portfolio.on_trade_executed(...)
                pass
            self.logger.debug("Strategy.generate_signal completed")
        except Exception:
            self.logger.exception("Exception while executing strategy.generate_signal")
            raise

    async def _run_once_internal(self) -> None:
        """Run strategy once while preventing overlapping runs."""
        if self._run_lock is None:
            self._run_lock = asyncio.Lock()

        if self._run_lock.locked():
            self.logger.info("Previous run still active; skipping this cycle")
            return

        async with self._run_lock:
            try:
                self.logger.debug("Starting strategy run")
                await self._call_strategy()
                self.logger.debug("Finished strategy run")
            except Exception:
                # Exception already logged in _call_strategy; swallow to keep scheduler alive
                pass

    async def _scheduler_loop(self) -> None:
        """Scheduler loop that runs strategy at fixed intervals without busy waiting."""
        if self._stop_event is None:
            self._stop_event = asyncio.Event()

        loop = asyncio.get_running_loop()
        while not self._stop_event.is_set():
            start = loop.time()
            await self._run_once_internal()
            elapsed = loop.time() - start
            wait_for = max(0.0, self.strategy.interval_seconds - elapsed)

            try:
                await asyncio.wait_for(self._stop_event.wait(), timeout=wait_for)
            except asyncio.TimeoutError:
                continue  # timeout -> next scheduled run

    async def start(self) -> None:
        """Start the periodic execution. Call from an active asyncio loop."""
        if self._task is not None and not self._task.done():
            self.logger.debug("Scheduler already running")
            return
        self._stop_event = asyncio.Event()
        self._run_lock = asyncio.Lock()
        self._task = asyncio.create_task(self._scheduler_loop())
        self.logger.info("Scheduler started")

    async def stop(self) -> None:
        """Stop the scheduler and wait for current run to finish."""
        if self._stop_event is None:
            self.logger.debug("Stop called but scheduler not running")
            return
        self._stop_event.set()
        if self._task is not None:
            try:
                await self._task
            except asyncio.CancelledError:
                self.logger.debug("Scheduler task was cancelled")
        self._task = None
        self._stop_event = None
        self._run_lock = None
        self.logger.info("Scheduler stopped")

    async def run_once(self) -> None:
        """Run the strategy immediately once (non\-blocking)."""
        await self._run_once_internal()



