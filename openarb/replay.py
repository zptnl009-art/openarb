"""Replay independent snapshots; no compounding or portfolio simulation."""
from collections import defaultdict
from .core import Settings, scan

def replay(quotes, settings: Settings):
    groups = defaultdict(list)
    for quote in quotes:
        groups[quote.timestamp].append(quote)
    return [(timestamp, scan(groups[timestamp], settings, timestamp)) for timestamp in sorted(groups)]
