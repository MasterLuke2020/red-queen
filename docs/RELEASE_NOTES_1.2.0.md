# Red Queen 1.2.0 — Smart Living and Smart Lighting

> [!WARNING]
> **BREAKING CHANGE — legacy `wnhf` installations must NOT use a normal in-place HACS/Marketplace update.**
> The integration domain changes from `wnhf` to `red_queen`. Disable any automatic update of this repository, retain the old version and perform a supervised, backed-up offline migration first. Existing installations must not load both packages. No automatic universal domain migration is included.

## What's new

- Smart Living house modes, messages and native Home Assistant controls.
- GUI scene and automation editor, with sunset/sunrise, time and state triggers.
- Vendor-neutral, explicitly selected Home Assistant light sources, including RGBW white-channel controls where supported.
- Guarded canonical ON/OFF dispatch for Red Queen semantic lights.
- Manual automation pause, quiet and occupancy-mode policies, optional missed-OFF reconciliation and configurable interlocks with existing HA automations.
- Persisted light selections survive delayed provider startup; live eligibility is checked again before dispatch.
- Consistent stable release diagnostics and a complete classification of 74 integration services.

## Installation and migration

For a fresh installation, add this repository as an integration in the Home Assistant Marketplace (or HACS on older supported HA installations), select version 1.2.0, and follow the integration setup. For manual installation, the package is `custom_components/red_queen`.

For existing `wnhf` installations, use a maintenance window and a complete consistent backup of Home Assistant configuration and registries, including its database and the previous integration package. Keep an independently recoverable copy.

1. With HA stopped, review and migrate only the relevant config-entry domain, entity registry platform and device identifier namespaces. Preserve original entity IDs, unique IDs, config-entry IDs and historical data. Do not globally replace `wnhf`.
2. Review active YAML and Lovelace service calls and the root integration configuration for the new `red_queen` namespace. Keep the historical `wnhf/` data directory and legacy Store keys.
3. Replace the old package with the new package, never loading both. Keep existing fallback automations enabled and configure their actual entity IDs and guarded lights in local `wnhf/smart_living.yaml` before enabling overlapping native rules.
4. Restart and verify integration loading, original identities, dashboards and actual safe device operation. If unsuccessful, restore the complete coherent old backup while HA is stopped.

See the [cutover checklist](RED_QUEEN_1_2_CUTOVER_CHECKLIST.md) for additional safeguards and the [integration README](../custom_components/red_queen/README.md) for an interlock example. Adapt the checklist to the actual site; the historical staging tools are not a universal production installer. Do not copy site-specific entity counts or example IDs into another installation.

## Validation

- Exact integration source: `9556bf2229a7d09819dc6499f0c790f25b0513d1` (195 files).
- All four GitHub checks passed on that source: static verification, hassfest, synthetic HA runtime and synthetic domain-upgrade regression.
- The exact integration package was deployed after a verified offline backup to a real installation on HA 2026.9.2, retaining all original Red Queen entity and device identities. Operator-confirmed functional checks passed.
- A separate HA Core upgrade to 2026.12.0 succeeded with the same Red Queen package, followed by operator-confirmed practical checks.

These results describe one production site plus synthetic test coverage. They do not establish compatibility with every HA version, provider, configuration or Marketplace upgrade path. The stable GitHub release is not a guarantee of automatic migration. A native Marketplace installation of this exact stable version has not yet been verified.

## Rollback

Keep the previous version and a consistent pre-update backup. Stop HA before restoring the old package, configuration and registries together. Do not restore only the package after changing registry domains.

Historical RC notes: [1.2.0-rc1](RELEASE_NOTES_1.2.0-rc1.md).
