# Red Queen 2.0.0-rc1

This is an unpublished release candidate, not stable production approval.
Technical domain and services: `red_queen`; semantic configuration:
`/config/red_queen/`. The last published stable version is 1.2.0.

**Breaking namespace migration:** 1.2 already has the same integration
domain, but preserved old entity/unique IDs, paths and Store keys. Existing
installations require a complete verified offline migration; do not update
the package in place across this boundary. The runtime registry guard is not
a migration engine. Keep a coherent cold backup and old version.

For current instructions visit the repository:
- [Installation](https://github.com/MasterLuke2020/red-queen/blob/namespace-cleanup/docs/INSTALLATION.md)
- [2.0 migration and rollback](https://github.com/MasterLuke2020/red-queen/blob/namespace-cleanup/docs/RED_QUEEN_2_0_UPGRADE.md)
- [Smart Lighting editor and text configuration](https://github.com/MasterLuke2020/red-queen/blob/namespace-cleanup/docs/RED_QUEEN_2_0_SMART_LIGHTING.md)
- [Release notes](https://github.com/MasterLuke2020/red-queen/blob/namespace-cleanup/docs/RELEASE_NOTES_2.0.0.md)

The optional Smart Living configuration is `/config/red_queen/smart_living.yaml`.
The first successful graphical editor save creates
`.storage/red_queen.smart_lighting_editor`, whose scene and automation lists
then take precedence over YAML. Editor saves do not switch lights. Native
fallback interlocks, quiet mode and manual pause retain their existing
behavior. Do not enable overlapping schedules without supervised handover.

Bundled older reference/qualification documents are historical: earlier
technical identifiers, API examples and release metadata refer only to
their respective versions.
