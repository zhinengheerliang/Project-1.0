from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

from .config import StrategyConfig
from .data import _session_date_from_timestamp
from .models import Bar, Signal
from .strategy import BrooksSPYStrategy


def _require_ib_insync():
    try:
        from ib_insync import IB, LimitOrder, MarketOrder, Order, Stock, StopOrder, util  # type: ignore
    except Exception as exc:
        raise RuntimeError(
            "ib_insync is required for IB paper trading. Install it in the local environment first."
        ) from exc
    return IB, LimitOrder, MarketOrder, Order, Stock, StopOrder, util


def _normalize_timestamp(value: object) -> str:
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S")
    return str(value)


def _ib_bars_to_internal(raw_bars: list) -> List[Bar]:
    bars: List[Bar] = []
    session_counts: dict[str, int] = {}
    for item in raw_bars:
        timestamp = _normalize_timestamp(getattr(item, "date"))
        session_date = _session_date_from_timestamp(timestamp)
        bar_index = session_counts.get(session_date, 0)
        session_counts[session_date] = bar_index + 1
        bars.append(
            Bar(
                timestamp=timestamp,
                open=float(getattr(item, "open")),
                high=float(getattr(item, "high")),
                low=float(getattr(item, "low")),
                close=float(getattr(item, "close")),
                volume=float(getattr(item, "volume", 0.0)),
                session_date=session_date,
                bar_index_in_session=bar_index,
            )
        )
    return bars


@dataclass
class SignalDecision:
    signal: Optional[Signal]
    bars: List[Bar]


@dataclass
class PositionState:
    size: float
    avg_cost: float


class IBPaperTrader:
    def __init__(self, connection_config, execution_config, strategy_config: StrategyConfig):
        self.connection_config = connection_config
        self.execution_config = execution_config
        self.strategy = BrooksSPYStrategy(strategy_config)
        self._ib = None

    def connect(self) -> None:
        IB, _, _, _, Stock, _, _ = _require_ib_insync()
        self._ib = IB()
        self._ib.connect(
            self.connection_config.host,
            self.connection_config.port,
            clientId=self.connection_config.client_id,
        )
        contract = Stock(
            self.execution_config.symbol,
            self.execution_config.exchange,
            self.execution_config.currency,
        )
        self._ib.qualifyContracts(contract)
        self._contract = contract

    def disconnect(self) -> None:
        if self._ib is not None and self._ib.isConnected():
            self._ib.disconnect()

    def fetch_signal_decision(self) -> SignalDecision:
        if self._ib is None:
            raise RuntimeError("IB client is not connected.")

        raw_bars = self._ib.reqHistoricalData(
            self._contract,
            endDateTime="",
            durationStr=self.execution_config.duration,
            barSizeSetting=self.execution_config.bar_size,
            whatToShow="TRADES",
            useRTH=self.execution_config.use_rth,
            formatDate=1,
            keepUpToDate=False,
        )
        bars = _ib_bars_to_internal(list(raw_bars))
        if not bars:
            return SignalDecision(signal=None, bars=[])

        ctx = self.strategy.build_context(bars)
        signal = self.strategy.generate_signal(ctx, len(bars) - 1)
        return SignalDecision(signal=signal, bars=bars)

    def current_position_size(self) -> float:
        state = self.current_position_state()
        return state.size if state is not None else 0.0

    def current_position_state(self) -> Optional[PositionState]:
        if self._ib is None:
            raise RuntimeError("IB client is not connected.")
        positions = self._ib.positions()
        for position in positions:
            contract = getattr(position, "contract", None)
            if contract is not None and getattr(contract, "symbol", "") == self.execution_config.symbol:
                return PositionState(
                    size=float(getattr(position, "position", 0.0)),
                    avg_cost=float(getattr(position, "avgCost", 0.0)),
                )
        return None

    def has_open_orders(self) -> bool:
        if self._ib is None:
            raise RuntimeError("IB client is not connected.")
        for trade in self._ib.openTrades():
            contract = getattr(trade, "contract", None)
            order = getattr(trade, "order", None)
            status = getattr(getattr(trade, "orderStatus", None), "status", "")
            if (
                contract is not None
                and getattr(contract, "symbol", "") == self.execution_config.symbol
                and status not in {"Cancelled", "Filled", "Inactive"}
                and order is not None
            ):
                return True
        return False

    def cancel_open_orders(self) -> int:
        if self._ib is None:
            raise RuntimeError("IB client is not connected.")
        cancelled = 0
        for trade in self._ib.openTrades():
            contract = getattr(trade, "contract", None)
            order = getattr(trade, "order", None)
            status = getattr(getattr(trade, "orderStatus", None), "status", "")
            if (
                contract is not None
                and getattr(contract, "symbol", "") == self.execution_config.symbol
                and order is not None
                and status not in {"Cancelled", "Filled", "Inactive"}
            ):
                self._ib.cancelOrder(order)
                cancelled += 1
        if cancelled:
            self._ib.sleep(1.0)
        return cancelled

    def _calculate_quantity(self, signal: Signal, equity: float) -> tuple[float, int]:
        risk_per_share = abs(signal.entry - signal.stop)
        if risk_per_share <= 0:
            raise RuntimeError("Signal risk per share is zero; refusing order.")

        dollars_at_risk = equity * self.strategy.config.risk_per_trade
        quantity = max(int(dollars_at_risk / risk_per_share), 1)
        return risk_per_share, quantity

    def place_paper_order(self, signal: Signal, equity: float) -> str:
        if self.execution_config.dry_run:
            return (
                f"DRY RUN: {signal.name} {signal.direction} "
                f"entry={signal.entry:.2f} stop={signal.stop:.2f}"
            )

        if self.connection_config.account_mode != "paper":
            raise RuntimeError("Execution is blocked unless account_mode='paper'.")

        if self._ib is None:
            raise RuntimeError("IB client is not connected.")

        _, LimitOrder, MarketOrder, _, _, StopOrder, _ = _require_ib_insync()

        risk_per_share, quantity = self._calculate_quantity(signal, equity)
        reward = risk_per_share * self.execution_config.target_r_multiple
        target = signal.entry + reward if signal.direction == "long" else signal.entry - reward

        action = "BUY" if signal.direction == "long" else "SELL"
        exit_action = "SELL" if action == "BUY" else "BUY"

        parent_id = self._ib.client.getReqId()
        parent = MarketOrder(action, quantity, orderId=parent_id, transmit=False)
        take_profit = LimitOrder(
            exit_action,
            quantity,
            round(target, 2),
            orderId=parent_id + 1,
            parentId=parent_id,
            transmit=False,
        )
        stop_loss = StopOrder(
            exit_action,
            quantity,
            round(signal.stop, 2),
            orderId=parent_id + 2,
            parentId=parent_id,
            transmit=True,
        )

        self._ib.placeOrder(self._contract, parent)
        self._ib.placeOrder(self._contract, take_profit)
        self._ib.placeOrder(self._contract, stop_loss)
        self._ib.sleep(1.0)
        return (
            f"ORDER SENT: {signal.name} {action} qty={quantity} "
            f"target={target:.2f} stop={signal.stop:.2f} bracketIds={parent_id}/{parent_id + 1}/{parent_id + 2}"
        )

    def flatten_position(self, reason: str) -> str:
        if self.execution_config.dry_run:
            return f"DRY RUN FLATTEN: reason={reason}"

        if self._ib is None:
            raise RuntimeError("IB client is not connected.")

        _, _, MarketOrder, _, _, _, _ = _require_ib_insync()
        position = self.current_position_state()
        if position is None or position.size == 0:
            return f"FLATTEN SKIPPED: no open {self.execution_config.symbol} position."

        cancelled = self.cancel_open_orders()
        action = "SELL" if position.size > 0 else "BUY"
        quantity = int(abs(position.size))
        order = MarketOrder(action, quantity)
        trade = self._ib.placeOrder(self._contract, order)
        self._ib.sleep(1.0)
        return (
            f"FLATTEN SENT: {action} qty={quantity} reason={reason} "
            f"cancelled_orders={cancelled} status={trade.orderStatus.status}"
        )
