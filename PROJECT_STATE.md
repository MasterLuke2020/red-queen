# Red Queen 2.0 release source record

This branch is the prepared stable 2.0.0 source. Version metadata identifies
the intended release, not approval of publication or installation.

- Prior stable: 1.2.0.
- The active namespace was migrated successfully on one real Container
  installation using 2.0.0-dev0. Runtime feature logic is unchanged in the
  stable-source package; version and diagnostic instructions are updated.
- RC1: `1415bf2f234b93fb9c734fa56860ce922e3000a1`. Static and synthetic
  checks, hassfest and reproducible package build passed. See the
  [qualification gate](docs/RED_QUEEN_2_0_RELEASE_GATE.md).
- Stable source requires its own exact-commit automated and package checks
  and explicit approval before public release. No new HA runtime validation
  or Marketplace automatic upgrade assertion.
- Installation and rollback: [2.0 upgrade](docs/RED_QUEEN_2_0_UPGRADE.md).
- Scene editing: [Smart Lighting](docs/RED_QUEEN_2_0_SMART_LIGHTING.md).

Detailed operator-specific project continuation and previous acceptance
remain recorded on the separate development branch, not in this stable
source tree. Never export private HA data or restore paths in public notes.
