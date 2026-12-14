# Public CEX data capture (experimental)

OpenArb supports an explicit one-shot capture of aggregated top-of-book prices and sizes for ETH/USD from Coinbase Exchange and Kraken Spot. It uses unauthenticated HTTPS GET requests to two fixed market-data endpoints only. No wallet, account, orders, or API key is needed. Offline replay and CI never call an exchange.

```sh
python -m openarb.capture --coinbase-fee-bps 30 --kraken-fee-bps 40 --output capture.csv > capture-metadata.json
python -m openarb scan --csv capture.csv
```

The fee values above are **hypothetical research inputs**, not verified exchange fees. Supply explicit fee assumptions for both venues. The output path must be new; retain the printed JSON metadata beside the CSV. Do not commit captured data unless you have verified the provider's redistribution terms. Availability depends on location, network and provider policies; failures stop the command instead of substituting mock data.

The two requests are sequential, with a three-second per-request timeout and a five-second batch acceptance window. Captures share a local receipt timestamp for independent snapshot replay. Metadata retains each receipt time, endpoint, elapsed duration and fee assumption. These are not exchange event timestamps, atomic observations, or proof of executable quotes. There is no polling, retry loop, streaming feed, DEX connector, cross-chain comparison or transfer functionality.

`cex-custodial` is a research grouping for this ETH/USD pair, not a chain identifier. Do not mix these rows with on-chain ETH, wrapped ETH or stablecoin pairs. The adapter does not verify exchange-specific settlement or withdrawal eligibility. Public prices can be stale. Use the synthetic dataset for reproducible CI.

## Official endpoint documentation

- [Coinbase Exchange product book](https://docs.cdp.coinbase.com/api-reference/exchange-api/rest-api/products/get-product-book)
- [Kraken Spot order book](https://docs.kraken.com/api-reference/market-data/get-order-book)

Unit fixtures are fictional examples matching the documented response structure. The live endpoint path requires separate user-side verification; passing offline tests does not establish live availability.
