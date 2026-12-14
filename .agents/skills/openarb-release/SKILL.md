---
name: openarb-release
description: Verify release readiness and draft honest release notes for OpenArb without publishing automatically.
---

# Release readiness

- Inspect the current main commit, version metadata, changelog, roadmap and documentation. Verify CI against the exact commit; if unavailable, say so.
- Run the offline test suite and example commands. Check that a new user can reproduce the synthetic experiment.
- List implemented features separately from planned or experimental features. Explicitly describe live-data verification gaps, research assumptions and absence of real order execution.
- Draft release notes and a checklist including version consistency, MIT license, source distribution, tests, limitations, and security-reporting channel.
- Do not create a tag, package publication, GitHub release or deployment without maintainer authorization.
