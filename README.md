# Red Queen

> **Namespace cleanup development branch** — version 2.0.0-dev0.
> Not qualified for installation or release. Read [PROJECT_STATE.md](PROJECT_STATE.md).
> The stable 1.2.0 installation guidance below describes the **previous release**;
> it is not valid for this development package.

> **Stable 1.2.0** — production acceptance completed; see [release notes](docs/RELEASE_NOTES_1.2.0.md).
> **Technical domain in 1.2:** `red_queen`.
> **BREAKING CHANGE:** Existing `wnhf` installations require a backed-up,
> supervised offline domain and service-reference migration. Disable any
> automatic update of this repository; do not use a normal HACS/Marketplace
> in-place update across this boundary.
>
> [1.2.0 release notes](docs/RELEASE_NOTES_1.2.0.md) ·
> [cutover/rollback guidance](docs/RED_QUEEN_1_2_CUTOVER_CHECKLIST.md).

**Red Queen** is a semantic home framework for Home Assistant. It models the house as
semantic objects and state, resolves native/canonical controls, and exposes a stable
Home Assistant surface for commissioning, operation and diagnostics.

> **Previous stable release:** `1.0.0`
> **Historical Home Assistant domain:** `wnhf`
> **Development lineage:** WNHF `1.40.0` / `WP-4.7.20.0`

## Smart Living and Smart Lighting in 1.2

Version 1.2 adds native house modes, messages, scene and automation editing,
explicit vendor-neutral light sources, guarded semantic switching, manual
pause and configurable fallback interlocks. See the [release notes](docs/RELEASE_NOTES_1.2.0.md)
for compatibility and installation guidance.

## Historical stable 1.0 scope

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
[the 1.0.0 package release notes](https://github.com/MasterLuke2020/red-queen/blob/v1.0.0/custom_components/wnhf/docs/RELEASE_NOTES_1.0.0.md).

## Installation

For fresh installations, use the Home Assistant Marketplace (HACS on older
supported versions) with the Red Queen repository and select the 1.2.0 release, or copy `custom_components/red_queen` to
`/config/custom_components/red_queen` and restart Home Assistant. For older
`wnhf` installations, perform the offline migration before starting 1.2.
Do not install both integration domains together.

Installation-owned semantic data remains below `/config/wnhf`. Existing manual
registries are not silently adopted or rewritten.

## License

Red Queen is licensed under the MIT License.

Copyright (c) 2026 Weidner Net - Ing. Lukas Weidner.
