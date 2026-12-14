"""Deterministic, fee-aware opportunity screening. No order execution."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from itertools import permutations

D = Decimal
BPS = D('10000')

def number(value, name='value') -> Decimal:
    try:
        n = D(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f'{name} must be a finite decimal') from exc
    if not n.is_finite():
        raise ValueError(f'{name} must be finite')
    if len(n.as_tuple().digits) > 28 or (n and not -18 <= n.adjusted() <= 18):
        raise ValueError(f'{name} exceeds supported decimal bounds')
    if not n:
        return D(0)
    return n

@dataclass(frozen=True)
class Quote:
    timestamp: int
    venue: str
    market: str
    bid: Decimal
    ask: Decimal
    bid_size: Decimal
    ask_size: Decimal
    fee_bps: Decimal
    network: str = 'ethereum'
    kind: str = 'cex'

    def __post_init__(self):
        if type(self.timestamp) is not int or not 0 <= self.timestamp <= 253402300799:
            raise ValueError('timestamp must be a Unix second between 1970 and 9999')
        for label in (self.venue, self.market, self.network):
            if not isinstance(label, str) or not 1 <= len(label) <= 128 or label != label.strip() or not label.isprintable():
                raise ValueError('venue, market and network must be printable, trimmed labels')
        if self.kind not in ('cex', 'dex'):
            raise ValueError('kind must be cex or dex')
        for name in ('bid', 'ask', 'bid_size', 'ask_size', 'fee_bps'):
            object.__setattr__(self, name, number(getattr(self, name), name))
        if not (0 < self.bid <= self.ask and self.bid_size > 0 and self.ask_size > 0):
            raise ValueError('invalid bid/ask or size')
        if not 0 <= self.fee_bps < BPS:
            raise ValueError('fee_bps must be in [0, 10000)')

@dataclass(frozen=True)
class Settings:
    quantity: Decimal = D('1')
    slippage_bps: Decimal = D('5')
    fixed_cost: Decimal = D('2')
    min_net: Decimal = D('0')
    max_age: int = 30
    max_skew: int = 5

    def __post_init__(self):
        for name in ('quantity','slippage_bps','fixed_cost','min_net'):
            object.__setattr__(self,name,number(getattr(self,name),name))
        if self.quantity <= 0 or not 0 <= self.slippage_bps < BPS or self.fixed_cost < 0 or self.min_net < 0:
            raise ValueError('invalid simulation settings')
        if any(type(v) is not int or v < 0 for v in (self.max_age,self.max_skew)):
            raise ValueError('age and skew must be nonnegative integers')

@dataclass(frozen=True)
class Opportunity:
    market: str
    network: str
    buy: str
    sell: str
    quantity: Decimal
    gross: Decimal
    fees: Decimal
    slippage: Decimal
    fixed_cost: Decimal
    net: Decimal
    net_bps: Decimal


def scan(quotes, settings: Settings, now: int) -> list[Opportunity]:
    """Screen pairs with matching market/network and sufficient quoted size.

    Uses pre-funded inventory assumptions, not sequential transfer execution.
    Cross-network routes are deliberately excluded until settlement is modeled.
    """
    latest = {}
    conflicts = set()
    for q in quotes:
        if not 0 <= now-q.timestamp <= settings.max_age:
            continue
        key = (q.market,q.network,q.venue)
        if key not in latest or q.timestamp > latest[key].timestamp:
            latest[key] = q
            conflicts.discard(key)
        elif q.timestamp == latest[key].timestamp and q != latest[key]:
            conflicts.add(key)
    eligible = [q for key,q in latest.items() if key not in conflicts]
    if len(eligible) > 200:
        raise ValueError('snapshot exceeds 200 distinct venue/market/network observations')
    results = []
    for buy, sell in permutations(eligible, 2):
        if buy.venue == sell.venue or (buy.market,buy.network) != (sell.market,sell.network):
            continue
        if abs(buy.timestamp-sell.timestamp) > settings.max_skew:
            continue
        qty = settings.quantity
        if min(buy.ask_size,sell.bid_size) < qty:
            continue
        buy_notional = buy.ask * qty
        sell_notional = sell.bid * qty
        slip = settings.slippage_bps/BPS
        paid = buy_notional*(1+slip)
        received = sell_notional*(1-slip)
        fees = paid*buy.fee_bps/BPS + received*sell.fee_bps/BPS
        gross = sell_notional-buy_notional
        slippage = (buy_notional+sell_notional)*slip
        net = gross-slippage-fees-settings.fixed_cost
        if net <= 0 or net < settings.min_net:
            continue
        results.append(Opportunity(buy.market,buy.network,buy.venue,sell.venue,qty,gross,fees,slippage,settings.fixed_cost,net,net/paid*BPS))
    return sorted(results,key=lambda r:(-r.net,r.market,r.buy,r.sell))
