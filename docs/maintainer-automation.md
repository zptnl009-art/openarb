# Proposed Codex-assisted maintenance plan

OpenArb is an early-stage open-source research project. We seek to use Codex to reduce routine maintenance work, not to authorize trades or operate wallets. Funding has not been awarded, and no automation described below is currently deployed.

| Workflow | Proposed use | Verification |
|---|---|---|
| PR review | Review adapter changes, normalization and arithmetic edge cases | Maintainer approval; deterministic CI |
| Regression tests | Generate fixtures for stale data, invalid prices, fee handling and liquidity | Reproducible assertions and offline tests |
| Issue triage | Suggest labels and identify duplicate bugs | Human confirmation before posting or closing |
| Security | Analyze parser, dependencies and public API integrations | Human security review; no access to trading credentials |
| Releases | Draft changelogs and migration notes | Maintainer checks every release |

Track actual maintenance metrics prospectively: test failures detected before merge, reproducibility of adapters, review turnaround, and release checklist completion. Never invent adoption or usage metrics. Keep model-generated suggestions separate from trusted input; no autonomous merge or publication by default. API spending would be capped and reviewed by the maintainer.
