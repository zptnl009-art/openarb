# OpenArb Research

[![CI](https://github.com/zptnl009-art/openarb/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/zptnl009-art/openarb/actions/workflows/ci.yml)

**An open-source, simulation-first Web3 arbitrage research toolkit.**

OpenArb aims to make cross-venue market research reproducible and accessible to independent developers. Instead of treating a price gap as profit, it makes fees, indicative slippage, quoted liquidity, timestamp alignment and fixed costs explicit. The long-term goal is a modular CEX/DEX and cross-chain research platform with independently testable integrations.

**Status: v0.1.0 — early prototype.** The core reads historical or synthetic CSV snapshots. An experimental opt-in command captures public ETH/USD order books from two centralized exchanges. No blockchain integration, trading, custody, signing or return guarantees are provided. Live endpoint availability has not been independently verified; no community adoption, audits or production deployments are claimed.

## Quick start

Requires Python 3.11 or newer; no third-party runtime dependencies. From the repository root:

```sh
python -m openarb scan
python -m openarb replay
python -m openarb stress
python -m openarb serve
```

Open `http://127.0.0.1:8765` in your browser to explore the included **synthetic** CEX/DEX snapshots, candidate routes and itemized costs. Stop the local server with Ctrl+C. Do not expose this development server to the internet.

```sh
python -m openarb replay --csv examples/synthetic_quotes.csv --quantity 1 --slippage-bps 5 --fixed-cost 2 --min-net 1
python -m unittest discover -s tests -v
```

On Windows, use `py -3` instead of `python` if needed. For an editable install (optional): `python -m pip install -e .`.

## Implemented features

- Typed quote model and CSV adapter interface for normalized CEX/DEX quotes.
- Directed buy/sell screening using executable-side bid/ask quotes, not mid-prices.
- Decimal-based fee and slippage calculations; fixed costs and minimum net threshold.
- Depth, timestamp freshness and inter-venue skew filters; cross-network routes excluded.
- Deterministic independent-snapshot replay, JSON CLI output and local browser dashboard.
- Four-scenario cost sensitivity report with candidate survival ratio and per-snapshot results.
- Strict CSV validation, bounded numeric inputs and order-independent handling of conflicting quotes.
- Experimental one-shot Coinbase and Kraken public order-book capture with receipt-time provenance and explicit fee assumptions.
- Repository-local Codex review and release-readiness skills; synthetic examples, automated tests and contributor guidance.

## Optional public market-data capture

See [public capture guide](docs/public-capture.md) for the one-shot read-only command, endpoint documentation, timing limitations, and CSV/metadata format. This opt-in command is not a streaming feed or a live-trading system. The default examples and CI remain offline.

## Data contract

CSV fields: `timestamp,venue,market,bid,ask,bid_size,ask_size,fee_bps,network,kind`.

Use Unix seconds (UTC), decimal prices denominated in the quote asset, sizes in base units, fees in basis points and `cex` or `dex` for kind. Use the **same base and quote asset identity**, units and network for comparable rows; token symbols alone do not prove equivalence. The importer accepts one market per dataset. For DEX rows, supply a size-aware indicative bid and ask and do not count a fee twice if it is already embedded in the quote. The built-in CSV is fictional, not historical market evidence.

CSV files are limited to 8 MiB and 20,000 data rows; a scan accepts at most 200 distinct eligible observations. Labels must be printable and trimmed. Numeric values use at most 28 significant digits and nonzero adjusted exponents from -18 to 18. Identical duplicate quotes are harmless; contradictory observations at the same latest timestamp cause that venue to be excluded rather than selected by input order.

## Model

For quantity `q`, buy ask `a`, sell bid `b`, slippage rate `s`, buy/sell fee rates `fb` and `fs`, and quote-currency fixed cost `c`:

```text
paid     = q × a × (1 + s)
received = q × b × (1 - s)
fees     = paid × fb + received × fs
net      = received - paid - fees - c
net_bps  = net / paid × 10,000
```

Only positive-net routes meeting all filters are emitted. This is an indicative pre-funded inventory model, not an execution simulator; no partial fills, rebalancing, inventory constraints, market impact beyond the inputs, MEV, latency races, bridge risk, chain finality or real settlement are modeled. Replay frames are independent, so adding their net estimates is not portfolio P&L. Do not use this prototype to make live trading decisions.

## Cost sensitivity research

```sh
python -m openarb stress --stress-slippage-bps 10 --stress-fixed-cost 5
```

Compare baseline, wider per-leg slippage, higher fixed cost and both together on identical snapshots. The increments are user-controlled hypothetical assumptions, not observed market conditions. The survival ratio measures which baseline candidate routes remain qualified under combined stress; it is not a probability of success or an investment return. See [reproducible experiment guide](docs/research-experiment.md).

## Architecture

```text
CSV / experimental public CEX capture
          ↓
Normalized Quote model → freshness / depth / network checks
          ↓
Fee-aware scanner → independent snapshot replay
          ↓
JSON CLI / localhost research dashboard
```

See [architecture](docs/architecture.md), [roadmap](ROADMAP.md), [contributing](CONTRIBUTING.md), [security](SECURITY.md) and [maintainer automation plan](docs/maintainer-automation.md).

## Community and governance

This is a new project seeking contributors, not an established ecosystem dependency. Useful contributions include data adapters, quote normalization fixtures, test cases, documentation and reproducibility improvements. See the contribution guide before opening a pull request. The project is released under the [MIT license](LICENSE).

Maintainers can use the repository-local [review skill](.agents/skills/openarb-review/SKILL.md) and [release skill](.agents/skills/openarb-release/SKILL.md) with Codex to standardize checks. They are documented manual workflows, not deployed autonomous agents.

No OpenAI affiliation, funding or endorsement is implied.
