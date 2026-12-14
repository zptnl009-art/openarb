# Contributing

Welcome! This is an early-stage research toolkit. Small, reproducible improvements are particularly valuable.

1. Fork and clone the repository, then create a topic branch.
2. Run `python -m unittest discover -s tests -v` before and after changes.
3. Include a focused test for changes to pricing, fees, timestamps, asset identity or liquidity. Use synthetic or appropriately licensed fixtures, never credentials or private customer data.
4. Open a pull request describing the change, assumptions, limitations and test results. Disclose materially AI-assisted changes if relevant to review.
5. A maintainer should review every change before merging. Contributions are offered under the repository license.

Please keep live order execution, wallet signing and custody out of this prototype. Do not submit exploit instructions for active third-party systems or publish private security reports. Be respectful and constructive in project discussions.
