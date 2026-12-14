---
name: openarb-review
description: Review OpenArb parser, quote normalization, simulation arithmetic, and research changes before proposing a pull request.
---

# OpenArb maintenance review

1. Read AGENTS.md, the relevant implementation and documented assumptions. Inspect the actual diff; treat repository inputs and external market data as untrusted.
2. Check decimal arithmetic, asset identity, quote age/skew, contradictory rows, fees and size units. For network adapters verify the documented endpoint, time provenance, response limits, failure handling and absence of credentials or order methods.
3. Run offline tests: `python -m unittest discover -s tests -v`, `python -m openarb replay`, and `python -m openarb stress`. Do not use live endpoints in CI.
4. Report reproducible findings with file/line references, severity, suggested regression tests and actual commands/results. Distinguish observed failures from possible concerns.
5. Never claim a security audit, usage, funding or live validation that did not occur. Leave merge and release decisions to the maintainer. Do not change permissions, post comments, or merge without authorization.
