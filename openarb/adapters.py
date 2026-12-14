"""Quote adapter boundary and deterministic CSV implementation."""
import csv
from pathlib import Path
from typing import Protocol
from .core import Quote

class QuoteSource(Protocol):
    def quotes(self) -> list[Quote]: ...

class CsvSource:
    def __init__(self, path: str | Path):
        self.path = Path(path)

    def quotes(self) -> list[Quote]:
        result = []
        with self.path.open(encoding='utf-8', newline='') as handle:
            reader = csv.DictReader(handle)
            required = {'timestamp','venue','market','bid','ask','bid_size','ask_size','fee_bps','network','kind'}
            if not required.issubset(reader.fieldnames or []):
                raise ValueError('missing quote CSV columns')
            for row in reader:
                try:
                    result.append(Quote(timestamp=int(row['timestamp']), **{k:row[k] for k in required-{'timestamp'}}))
                except (TypeError, ValueError, AttributeError) as exc:
                    raise ValueError(f'invalid CSV row {reader.line_num}: {exc}') from exc
        if len({q.market for q in result}) > 1:
            raise ValueError("CSV must contain one market per dataset")
        return result
