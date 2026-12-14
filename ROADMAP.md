# Development roadmap

Stages are proposed targets, not delivery commitments. Features marked complete refer only to code in this repository.

## v0.1 — research foundation (implemented)
- [x] CSV quote ingestion and decimal normalization
- [x] Fee-aware pair screening, quote age/skew/depth filters
- [x] Independent historical snapshot replay and local dashboard
- [x] Synthetic dataset, unit and HTTP tests, CI configuration
- [x] Four-scenario cost sensitivity analysis (independent snapshots)
- [x] Bounded CSV parsing and deterministic conflict rejection

## v0.2 — reproducible read-only market data (in progress)
- [x] Experimental one-shot Coinbase/Kraken ETH/USD book capture with explicit receipt timestamps, fees and offline fixture tests
- [ ] Verify public endpoints in a live environment; add exchange event provenance, rate-limit handling and broader market coverage
- [ ] DEX quote adapter with contract/token identity verification, block provenance and size-aware quotes
- [ ] Explicit fee-inclusion conventions and fixtures for both adapter types
- [x] CSV capture with schema-versioned JSON source metadata
- [ ] Unified capture/replay schema with exchange event timestamps and DEX provenance

Exit criterion: recorded fixtures produce reproducible results offline; malformed, stale and inconsistent quotes fail closed.

## v0.3 — simulation and risk modeling (planned)
- [ ] Inventory and balance constraints, partial fills, order-book depth and AMM impact
- [ ] Chain-specific fee estimates and gas conversion with provenance
- [ ] Latency, failed fills, inventory rebalance and extended stress scenarios
- [ ] Portfolio replay with documented assumptions and benchmarks

Exit criterion: simulation reconciles all balances and costs under deterministic tests.

## v0.4 — cross-chain research (planned)
- [ ] Chain/token identity registry; explicit asset equivalence
- [ ] Bridge fees, delays, finality, availability and failure assumptions
- [ ] Cross-chain route research with no asset transfer or real order submission

Exit criterion: no cross-chain route is reported without explicit settlement assumptions and test coverage.

## v0.5 — contributor ecosystem (planned)
- [ ] Versioned adapter SDK and integration examples
- [ ] Public release artifacts, release notes and compatibility policy
- [ ] Maintainer-reviewed Codex-assisted PR review, issue triage and regression testing
- [ ] Document independent use and feedback only when it actually occurs

Any future live execution capability is out of scope for these releases. It would require a separate threat model, user authorization, security review and legal/compliance evaluation.
