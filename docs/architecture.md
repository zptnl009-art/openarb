# Architecture and design constraints

## Layers

| Layer | Current | Future |
|---|---|---|
| Input | CSV adapter, `QuoteSource` protocol, experimental CEX snapshot capture | Streaming CEX and read-only DEX integrations |
| Model | Immutable Decimal quotes | Canonical token identities, provenance and depth curves |
| Screening | Same market/network directed pairs | Inventory-aware route simulation |
| Replay | Independent timestamp groups and four-scenario sensitivity analysis | Portfolio state, settlement and latency |
| Presentation | CLI JSON and loopback dashboard | Versioned API and optional persistent storage |

The scanner filters observations relative to an explicit reference timestamp, takes the latest observation per venue/market/network, checks time skew, and evaluates directed venue pairs. Complexity is O(n²) in the number of unique venues for a market/network. The scanner has no network or credential access. The separate opt-in capture module uses fixed public GET endpoints with bounded responses and a local receipt-time batch; it never submits orders. The CLI uses the newest timestamp in the dataset for the scan command, not the current time, so historical input is always clearly labeled.

## Trust boundaries

CSV values are untrusted; validate finite decimal values and bounds. Public market data can be stale, manipulated or inconsistent. Network names are not canonical asset verification. The HTTP dashboard binds to loopback and exposes only precomputed replay data. It has no authentication and is not a production service. Rendering uses text nodes, not untrusted HTML. No secrets are required or accepted.

## Known limitations

The DEX quote is normalized externally; no AMM pricing or contract query is implemented. No streaming feeds, portfolio persistence, order execution, signing, wallet custody, risk guarantees or real settlement. Fixed costs apply per candidate in quote-currency units; choose them explicitly for the market being researched. Exact duplicates are harmless; contradictory observations at the latest timestamp exclude the venue from that scan. A strictly newer observation clears the conflict. CSV limits and a 200-observation scan bound reduce resource exposure; this remains a local research tool, not an untrusted-data production service. Candidate net values cannot be treated as realized profit.
