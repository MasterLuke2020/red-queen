# Red Queen 2.0.0 — unified namespace

**Breaking release.** Use only the explicitly published v2.0.0 release;
prepared source is not installation approval or universal upgrade qualification.
The preceding stable version is 1.2.0.

## Breaking changes

- Consistent `red_queen` technical namespace for generated entity unique
  IDs, affected entity IDs, semantic configuration, persistent Store keys,
  event and attribute names, and related contract references.
- Same integration domain and canonical service `red_queen.execution_execute`
  as 1.2.0; no second integration or permanent legacy compatibility layer.
- Existing legacy registry ownership/prefixes block setup before runtime
  registration. The startup guard does not transform files or registries.
- Existing installations need a supervised **offline** migration of the
  full affected configuration, records and consumers. Do not perform a normal
  in-place Marketplace/HACS update. Historical archives are not rewritten.
- New configuration root: `/config/red_queen`; the Smart Living and
  Smart Lighting editor storage keys use the new prefix. No prior Store is
  required to exist if it was never saved.

## Preserved scope

The 1.2 Smart Living house modes, messages, graphical scene/scheduler editor,
native and vendor-neutral lighting sources, RGB/RGBW, manual pause and
fallback interlocks remain. Scenes may be maintained in YAML or via the
Home Assistant config flow, with the editor Store taking precedence after
its first save. Native lighting, covers, openings, locks, garage, Plant Care,
managed commissioning, dashboard generation, canonical execution and
diagnostic services remain supported within their existing contracts.
There are 74 declared HA services; canonical execution API remains 1.0,
canonical real-execution contract remains 2.3-rc11.

## Installation and migration

- [Installation](INSTALLATION.md) — fresh installs and current paths.
- [Breaking 1.2.0 → 2.0 migration and rollback](RED_QUEEN_2_0_UPGRADE.md).
- [Smart Lighting guide](RED_QUEEN_2_0_SMART_LIGHTING.md) — GUI, YAML,
  direct text editing, scheduling and interlocks.

## Evidence and limits

The namespace development candidate was activated on an existing Home
Assistant Container 2026.12.0 installation following a full cold backup and
copy-only transformation. Entity/device registry record identities were
preserved; SQLite metadata keys were migrated with original primary keys
and historical measurement rows untouched. Operator-confirmed functional
checks and re-baselined external dashboard bindings passed. A post-cutover
lexical/registry audit found no active legacy references within its
reviewed scope. The original package's startup INFO marker was not captured;
the operator confirmed actual functionality.

This is evidence for one real site, not for every configuration, Recorder
backend or HA version. The 2.0 release source differs from the accepted development candidate only
in version/release metadata and upgrade diagnostic documentation within the
installed package. Exact-source static/synthetic tests and packaging are
recorded separately; this is not a new exact-version live HA boot. No fresh native Marketplace installation or automatic
2.0 upgrade is asserted. Keep a complete coherent rollback.
