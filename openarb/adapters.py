"""Quote adapter boundary and bounded CSV implementation."""
import csv
from pathlib import Path
from typing import Protocol
from .core import Quote

MAX_BYTES = 8 * 1024 * 1024
MAX_ROWS = 20_000
REQUIRED = {'timestamp','venue','market','bid','ask','bid_size','ask_size','fee_bps','network','kind'}

class QuoteSource(Protocol):
    def quotes(self) -> list[Quote]: ...

class CsvSource:
    def __init__(self, path: str | Path):
        self.path = Path(path)

    def quotes(self) -> list[Quote]:
        if not self.path.is_file() or self.path.stat().st_size > MAX_BYTES:
            raise ValueError('CSV must be a regular file no larger than 8 MiB')
        result = []
        try:
            with self.path.open(encoding='utf-8-sig', newline='') as handle:
                reader = csv.DictReader(handle, strict=True)
                fields = reader.fieldnames or []
                if set(fields) != REQUIRED or len(fields) != len(REQUIRED):
                    raise ValueError('CSV header must contain each required column exactly once')
                for row in reader:
                    if len(result) >= MAX_ROWS:
                        raise ValueError('CSV exceeds 20000 data rows')
                    try:
                        if None in row or any(value is None for value in row.values()):
                            raise ValueError('incorrect number of fields')
                        result.append(Quote(timestamp=int(row['timestamp']), **{k:row[k] for k in REQUIRED-{'timestamp'}}))
                    except (TypeError, ValueError, AttributeError) as exc:
                        raise ValueError(f'invalid CSV row {reader.line_num}: {exc}') from exc
        except (csv.Error, UnicodeError) as exc:
            raise ValueError(f'invalid CSV encoding or syntax: {exc}') from exc
        if not result:
            raise ValueError('CSV contains no data rows')
        if len({q.market for q in result}) > 1:
            raise ValueError('CSV must contain one market per dataset')
        return result
