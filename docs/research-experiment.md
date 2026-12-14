# Reproducible sensitivity experiment

## Question

How sensitive are candidate routes in the fictional example dataset to additional per-leg slippage and fixed quote-currency costs?

## Reproduce

From the repository root, using Python 3.11+:

```sh
python -m unittest discover -s tests -v
python -m openarb stress --csv examples/synthetic_quotes.csv --quantity 1 --slippage-bps 5 --fixed-cost 2 --stress-slippage-bps 10 --stress-fixed-cost 5
```

All four scenarios share the same three independent synthetic timestamps, quantity, quoted liquidity, venue fees, and freshness constraints. Baseline assumes 5 bps slippage per leg and 2 quote units fixed cost; higher-slippage assumes 15 bps; higher-fixed-cost assumes 7 units; combined assumes both. These are illustrative inputs, not measured market conditions.

## Interpret

- Baseline has three qualified route observations across the three snapshots; one snapshot has no qualified route.
- Compare qualified routes, snapshots containing candidates, and best indicative net per snapshot.
- The survival ratio is the number of baseline route observations still qualified under the combined profile divided by the baseline count. It is null if the baseline has no candidates.
- Do not sum indicative net values or interpret the ratio as a probability of fill, profitability, or return on capital.

All quotes are fictional. The same route at different timestamps is a separate observation. Competing routes may reuse liquidity. The scanner does not simulate asset inventory, execution, transfer, settlement, price impact beyond supplied quotes and slippage assumptions, or chain risk.

## Extend the experiment

Contributors can provide a licensed recorded dataset following the README data contract, document source timestamps, fees, assets and units, and add regression tests. Keep credentials and private data out of fixtures. See [contributing](../CONTRIBUTING.md).
