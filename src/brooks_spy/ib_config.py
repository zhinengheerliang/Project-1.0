from dataclasses import dataclass


@dataclass(frozen=True)
class IBConnectionConfig:
    host: str = "127.0.0.1"
    port: int = 7497
    client_id: int = 24
    account_mode: str = "paper"


@dataclass(frozen=True)
class IBExecutionConfig:
    symbol: str = "SPY"
    exchange: str = "SMART"
    currency: str = "USD"
    bar_size: str = "5 mins"
    duration: str = "3 D"
    use_rth: bool = True
    dry_run: bool = True
    connect_only: bool = False
    poll_interval_seconds: int = 30
    target_r_multiple: float = 2.0
    flatten_time: str = "15:55"
