# Agent instructions

- Keep this prototype simulation-only. Do not implement live execution, wallet signing, credential storage or asset transfers without explicit project-owner scope change and a separate review.
- Use Python 3.11+ and the standard library for the core; use Decimal for financial arithmetic.
- Run `python -m unittest discover -s tests -v` for every change. Add focused regression cases.
- Treat input files and external market data as untrusted. Never use secret keys or private data in tests.
- Document assumptions, fixture provenance, limitations and actual verification. Never fabricate usage, contributors, audit results or funding status.
- Keep README, ROADMAP and implementation status consistent. Do not merge or publish without authorized maintainer review.
