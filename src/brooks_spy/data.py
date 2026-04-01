from __future__ import annotations

import csv
from pathlib import Path
from typing import List

from .models import Bar


def _session_date_from_timestamp(timestamp: str) -> str:
    return timestamp.split(" ")[0]


def load_bars_from_csv(csv_path: str, max_bars: int | None = None) -> List[Bar]:
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    bars: List[Bar] = []
    session_counts: dict[str, int] = {}

    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"timestamp", "open", "high", "low", "close", "volume"}
        if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
            raise ValueError(
                "CSV must contain columns: timestamp, open, high, low, close, volume"
            )

        for row in reader:
            timestamp = row["timestamp"].strip()
            session_date = _session_date_from_timestamp(timestamp)
            session_index = session_counts.get(session_date, 0)
            session_counts[session_date] = session_index + 1

            bars.append(
                Bar(
                    timestamp=timestamp,
                    open=float(row["open"]),
                    high=float(row["high"]),
                    low=float(row["low"]),
                    close=float(row["close"]),
                    volume=float(row["volume"]),
                    session_date=session_date,
                    bar_index_in_session=session_index,
                )
            )
            if max_bars is not None and len(bars) >= max_bars:
                break

    return bars
