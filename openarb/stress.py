"""Deterministic sensitivity analysis, not portfolio P&L or execution."""
from dataclasses import replace
from decimal import Decimal
from .core import Settings, number, BPS
from .replay import replay

def stress_report(quotes, settings: Settings, extra_slippage_bps=10, extra_fixed_cost=5):
    """Compare identical independent snapshots under four cost assumptions."""
    extra_slip = number(extra_slippage_bps, 'extra_slippage_bps')
    extra_cost = number(extra_fixed_cost, 'extra_fixed_cost')
    if extra_slip < 0 or extra_cost < 0 or settings.slippage_bps + extra_slip >= BPS:
        raise ValueError('stress increments must be nonnegative and total slippage below 10000 bps')
    quotes = list(quotes)
    profiles = {
        'baseline': settings,
        'higher_slippage': replace(settings, slippage_bps=settings.slippage_bps + extra_slip),
        'higher_fixed_cost': replace(settings, fixed_cost=settings.fixed_cost + extra_cost),
        'combined': replace(settings, slippage_bps=settings.slippage_bps + extra_slip, fixed_cost=settings.fixed_cost + extra_cost),
    }
    summaries = {}
    for name, profile in profiles.items():
        frames = replay(quotes, profile)
        qualified = {(t, r.market, r.network, r.buy, r.sell) for t, rows in frames for r in rows}
        best = max((r.net for _, rows in frames for r in rows), default=None)
        summaries[name] = {
            'slippage_bps': profile.slippage_bps,
            'fixed_cost': profile.fixed_cost,
            'snapshots': len(frames),
            'snapshots_with_candidates': sum(bool(rows) for _, rows in frames),
            'qualified_routes': len(qualified),
            'best_indicative_net': best,
            'per_snapshot': [{'timestamp': t, 'qualified_routes': len(rows), 'best_indicative_net': rows[0].net if rows else None} for t, rows in frames],
        }
        if name == 'baseline':
            baseline = qualified
        if name == 'combined':
            survivors = len(baseline & qualified)
    return {
        'mode': 'independent historical sensitivity analysis; not portfolio P&L',
        'quantity': settings.quantity,
        'min_net': settings.min_net,
        'scenarios': summaries,
        'baseline_routes_surviving_combined': survivors,
        'survival_ratio': Decimal(survivors) / Decimal(len(baseline)) if baseline else None,
    }
