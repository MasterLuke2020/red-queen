# Red Queen

> **Prepared version:** `1.2.0` (stable metadata; publication and site acceptance pending).
> **Technical domain in 1.2:** `red_queen`.
> **Breaking change:** Existing `wnhf` installations require a backed-up,
> offline domain and service-reference migration; do not use a normal HACS
> in-place update across this boundary.
>
> [Previous RC notes](docs/RELEASE_NOTES_1.2.0-rc1.md) ·
> [cutover/rollback guidance](docs/RED_QUEEN_1_2_CUTOVER_CHECKLIST.md).

**Red Queen** is a semantic home framework for Home Assistant. It models the house as
semantic objects and state, resolves native/canonical controls, and exposes a stable
Home Assistant surface for commissioning, operation and diagnostics.

> **Previously published stable release:** `1.0.0`
> **Historical Home Assistant domain:** `wnhf`
> **Development lineage:** WNHF `1.40.0` / `WP-4.7.20.0`

## Stable 1.0 scope

Red Queen 1.0 promotes the fully qualified RC14 feature set to the first stable line.

- Managed commissioning and transaction-safe configuration.
- Stable semantic IDs and explicit ownership modes.
- Native Home Assistant lights, covers, openings, locks, garage and Plant Care.
- Native generated `/red-queen` dashboard.
- Entity/Provider diagnostics and dashboard freshness tracking.
- Read-only Migration & Repair preview.
- Explicit, source-SHA guarded manual → managed adoption with mandatory backup.
- Guided managed repair for supported entity and Home Assistant area/floor references.
- Guarded canonical physical execution, including `garage.stop`.
- HACS installation metadata and Red Queen brand assets.

No new climate, media or larger Plant Care domain is added in 1.0.

## Canonical real-execution surface

```text
lighting.turn_on
lighting.turn_off
covers.open
covers.close
covers.blades_open
covers.blades_close
garage.open
garage.close
garage.stop
openings.lock
openings.unlock
openings.release
notifications.send
notifications.announce
notifications.route
plants.record_watering
```

Canonical execution entry point in 1.2: `red_queen.execution_execute`
Canonical execution API: `1.0`
Canonical real-execution contract: `2.3-rc11`

## Historical 1.0 qualification status

Stable functional, HACS and final exact-package qualification are **LIVE VERIFIED**.

Final frozen source commit:

`21f2f948d2bd44c9d4723afd316b30dacc4a0aa3`

Final qualified package:

- Archive: `red_queen_1.0.0.zip`
- Integration files: `184`
- Size: `443865` bytes
- SHA-256:
  `dde35ba7a2139689ca8868e0572227da80ecaead2523c226d7cd3548c487299a`

Verified coverage includes clean fresh installation, managed commissioning, RC14 →
1.0.0 upgrade, restart persistence, fail-closed registry recovery, config-entry
remove/re-add, clean runtime operation, real HACS clean install, HACS redownload and
byte-identical preservation of `/config/wnhf`. The final immutable ZIP was then
installed exactly and passed startup, persistence and UI/dashboard requalification.

See `docs/STABLE_1_0_VALIDATION.md` and
`custom_components/wnhf/docs/RELEASE_NOTES_1.0.0.md`.

## Installation

After 1.2 is published, fresh installations should use HACS with the Red Queen
repository, or copy `custom_components/red_queen` to
`/config/custom_components/red_queen` and restart Home Assistant. For older
`wnhf` installations, perform the offline migration before starting 1.2.
Do not install both integration domains together.

Installation-owned semantic data remains below `/config/wnhf`. Existing manual
registries are not silently adopted or rewritten.

## License

Red Queen is licensed under the MIT License.

Copyright (c) 2026 Weidner Net - Ing. Lukas Weidner.
