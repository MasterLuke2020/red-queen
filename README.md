# Red Queen

**Red Queen** is a semantic home framework for Home Assistant. It models
rooms, lights, covers, openings, locks, garage and plants, resolves
native/canonical controls and exposes a guided commissioning, operation,
diagnostics and Smart Living interface.

> **Red Queen 2.0.0** — use the [published release](https://github.com/MasterLuke2020/red-queen/releases/tag/v2.0.0) only after it exists; a prepared source branch is not installation approval. Previous stable: [1.2.0](https://github.com/MasterLuke2020/red-queen/releases/tag/v1.2.0).
> **Breaking change:** Do not use a normal HACS/Marketplace update from
> 1.2.0 to 2.0. Entity/unique IDs, references, data paths and persistent
> stores must be migrated offline as a coherent transaction. See the
> [migration and rollback guide](docs/RED_QUEEN_2_0_UPGRADE.md).

## Features

- Managed commissioning, semantic objects and explicit registry ownership.
- Native lights, covers, openings, locks, garage and Plant Care.
- Generated `/red-queen` dashboard, provider and entity diagnostics.
- Explicit validated managed repairs and canonical feedback-aware execution.
- Smart Living house modes and messaging; graphical light scene and
  automation editor, JSON Store or YAML-based scenes, RGB/RGBW when
  supported by the actual light, manual pause and fallback interlocks.

The 2.0 line unifies the technical namespace. It retains the 1.2 feature
scope, rather than adding new hardware capabilities.

## Documentation

- [Installation and setup](docs/INSTALLATION.md)
- [Upgrade 1.2.0 → 2.0, backup and rollback](docs/RED_QUEEN_2_0_UPGRADE.md)
- [Smart Lighting: create scenes in GUI and text files](docs/RED_QUEEN_2_0_SMART_LIGHTING.md)
- [Registry configuration](docs/CONFIGURATION.md)
- [Release notes](docs/RELEASE_NOTES_2.0.0.md)
- [Release status](docs/RELEASE_STATUS.md)
- [Deutsch](docs/README_DE.md)

The technical HA domain remains `red_queen`, semantic configuration
is under `/config/red_queen/`. New automations should use the canonical
`red_queen.execution_execute` service (API 1.0, real-execution contract
2.3-rc11); consult `red_queen.public_api` or
[service definitions](custom_components/red_queen/services.yaml).

Historical 1.0/1.2 documents describe their own frozen versions and are
retained for traceability. Do not apply their old paths or deployment
instructions to 2.0. [Documentation index](docs/README.md).

## License

MIT — Copyright (c) 2026 Weidner Net - Ing. Lukas Weidner.
