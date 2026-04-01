from __future__ import annotations

import argparse
from pathlib import Path
import time
from datetime import datetime
from zoneinfo import ZoneInfo

from .config import StrategyConfig
from .ib_config import IBConnectionConfig, IBExecutionConfig
from .ib_execution import IBPaperTrader


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run Brooks SPY v2.4 against IB paper account.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=7497)
    parser.add_argument("--client-id", type=int, default=24)
    parser.add_argument("--connect-only", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--paper-orders", action="store_true")
    parser.add_argument("--watch", action="store_true")
    parser.add_argument("--poll-interval", type=int, default=30)
    parser.add_argument("--symbol", default="SPY")
    parser.add_argument("--auto-session", action="store_true")
    parser.add_argument("--log-file")
    return parser


def _now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _us_eastern() -> ZoneInfo:
    try:
        return ZoneInfo("US/Eastern")
    except Exception as exc:
        raise RuntimeError(
            "US/Eastern timezone data is required for --auto-session. Install tzdata in the active environment first."
        ) from exc


def _now_eastern() -> datetime:
    return datetime.now(_us_eastern())


def _session_bounds(now_eastern: datetime) -> tuple[datetime, datetime]:
    session_open = now_eastern.replace(hour=9, minute=30, second=0, microsecond=0)
    session_close = now_eastern.replace(hour=16, minute=0, second=0, microsecond=0)
    return session_open, session_close


def _flatten_cutoff(now_eastern: datetime, flatten_time: str) -> datetime:
    hour_text, minute_text = flatten_time.split(":")
    return now_eastern.replace(
        hour=int(hour_text),
        minute=int(minute_text),
        second=0,
        microsecond=0,
    )


def _append_log(log_file: str | None, message: str) -> None:
    if not log_file:
        return
    path = Path(log_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(message + "\n")


def _emit(message: str, log_file: str | None) -> None:
    print(message)
    _append_log(log_file, message)


def _run_once(trader: IBPaperTrader, strategy: StrategyConfig) -> tuple[str | None, str]:
    decision = trader.fetch_signal_decision()
    if not decision.bars:
        return None, f"[{_now_text()}] No bars returned from IB historical data request."

    last_bar = decision.bars[-1]
    bar_key = last_bar.timestamp

    position_state = trader.current_position_state()
    if position_state is not None and position_state.size != 0:
        return (
            bar_key,
            f"[{_now_text()}] Last bar: {last_bar.timestamp} close={last_bar.close:.2f} | "
            f"Open SPY position={position_state.size:.0f}. Waiting for bracket exits or session cutoff.",
        )

    if trader.has_open_orders():
        return (
            bar_key,
            f"[{_now_text()}] Last bar: {last_bar.timestamp} close={last_bar.close:.2f} | "
            "Existing SPY bracket/order workflow still active. No new order sent.",
        )

    if decision.signal is None:
        return bar_key, f"[{_now_text()}] Last bar: {last_bar.timestamp} close={last_bar.close:.2f} | No v2.4 signal."

    equity_assumption = strategy.initial_equity
    result = trader.place_paper_order(decision.signal, equity_assumption)
    return (
        bar_key,
        f"[{_now_text()}] Last bar: {last_bar.timestamp} close={last_bar.close:.2f} | "
        f"Signal={decision.signal.name} {decision.signal.direction} entry={decision.signal.entry:.2f} "
        f"stop={decision.signal.stop:.2f} | {result}",
    )


def main() -> None:
    args = build_parser().parse_args()
    if args.paper_orders and args.dry_run:
        raise SystemExit("Choose either --dry-run or --paper-orders, not both.")
    if args.paper_orders and not args.watch:
        raise SystemExit("--paper-orders requires --watch so the session can keep managing exits.")
    if args.paper_orders and not args.auto_session:
        raise SystemExit("--paper-orders requires --auto-session for session-bound execution safety.")

    connection = IBConnectionConfig(
        host=args.host,
        port=args.port,
        client_id=args.client_id,
        account_mode="paper",
    )
    execution = IBExecutionConfig(
        symbol=args.symbol,
        connect_only=args.connect_only,
        dry_run=not args.paper_orders,
        poll_interval_seconds=args.poll_interval,
    )
    strategy = StrategyConfig()

    if execution.symbol != "SPY":
        raise SystemExit("Only SPY is enabled in the current paper-trading scaffold.")

    trader = IBPaperTrader(connection, execution, strategy)
    try:
        trader.connect()
        _emit(
            f"Connected to IB paper API at {connection.host}:{connection.port} "
            f"clientId={connection.client_id}",
            args.log_file,
        )

        if execution.connect_only:
            _emit("Connection test complete.", args.log_file)
            return

        if not args.watch:
            _, message = _run_once(trader, strategy)
            _emit(message, args.log_file)
            return

        _emit(
            f"Watch mode started for {execution.symbol}. Polling every "
            f"{execution.poll_interval_seconds} seconds. Press Ctrl+C to stop.",
            args.log_file,
        )
        last_emitted_bar: str | None = None
        while True:
            if args.auto_session:
                now_eastern = _now_eastern()
                session_open, session_close = _session_bounds(now_eastern)
                flatten_cutoff = _flatten_cutoff(now_eastern, execution.flatten_time)
                if now_eastern < session_open:
                    wait_seconds = min(
                        execution.poll_interval_seconds,
                        max(int((session_open - now_eastern).total_seconds()), 1),
                    )
                    if last_emitted_bar != "__waiting_for_open__":
                        _emit(
                            (
                                f"[{_now_text()}] Waiting for US session open at "
                                f"{session_open.strftime('%Y-%m-%d %H:%M:%S %Z')}."
                            ),
                            args.log_file,
                        )
                        last_emitted_bar = "__waiting_for_open__"
                    time.sleep(wait_seconds)
                    continue
                if now_eastern >= flatten_cutoff:
                    position_state = trader.current_position_state()
                    if position_state is not None and position_state.size != 0:
                        _emit(
                            (
                                f"[{_now_text()}] Flatten cutoff reached at "
                                f"{flatten_cutoff.strftime('%Y-%m-%d %H:%M:%S %Z')} | "
                                f"{trader.flatten_position('session_cutoff')}"
                            ),
                            args.log_file,
                        )
                if now_eastern >= session_close:
                    _emit(
                        (
                            f"[{_now_text()}] US session closed at "
                            f"{session_close.strftime('%Y-%m-%d %H:%M:%S %Z')}. Auto-session stopped."
                        ),
                        args.log_file,
                    )
                    return

            bar_key, message = _run_once(trader, strategy)
            if bar_key != last_emitted_bar or ("DRY RUN:" in message or "ORDER SENT:" in message):
                _emit(message, args.log_file)
                last_emitted_bar = bar_key
            time.sleep(execution.poll_interval_seconds)
    finally:
        trader.disconnect()


if __name__ == "__main__":
    main()
