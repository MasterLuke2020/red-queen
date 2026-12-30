# Upgrade and compatibility

**2.0 is a breaking namespace migration, not an ordinary in-place update.**

- Current planned integration domain and service namespace: `red_queen`.
- Semantic/persistent path: `/config/red_queen`.
- New generated unique-ID prefix: `red_queen_`.
- Canonical service: `red_queen.execution_execute` (API 1.0).
- Previous 1.2 uses the same service domain but legacy entity IDs and stores.
  Previous 1.0/1.1 uses the legacy integration domain.

Follow the [complete 2.0 guide](RED_QUEEN_2_0_UPGRADE.md) for verified 1.2
installations; take and preserve a consistent cold backup. Do not use
automatic HACS/Marketplace upgrading. The [installation guide](INSTALLATION.md)
covers fresh installations. [Release notes](RELEASE_NOTES_2.0.0.md) explain
scope and qualifications.

Older versions and their documentation remain available through their
published Git tags. Their instructions apply only to those versions.
