# Red Queen 1.2.0

Red Queen is a semantic Home Assistant framework. **Red Queen** is the product
name and `red_queen` is the technical integration domain in 1.2.
The previous installation used the technical domain `wnhf`.

**Breaking domain change:** New installations use `red_queen`. Existing
`wnhf` installations must not use a normal in-place HACS update; back up
and migrate the affected configuration and registries offline first.
Stable version metadata does not imply publication or site acceptance.

## Compatibility contracts

- Old Home Assistant `entity_id`, `unique_id` and config-entry IDs are
  deliberately preserved, including historical `wnhf_*` entity IDs.
  Renaming these IDs in the UI is **not** a side effect of the domain upgrade.
- Existing house registry/config files remain under the `wnhf/` data directory
  for compatibility; this is not a second installed integration.
- Existing `.storage/wnhf.dashboard`, `.storage/wnhf.smart_living` and
  any already-created Smart Lighting editor state are preserved.
- New service calls use the `red_queen.*` service domain. Old
  `wnhf.*` service calls must be migrated in YAML and Lovelace before cutover.
- RGBW scenes can select eligible Home Assistant light providers; native Red
  Queen semantic lights use their guarded canonical on/off execution.

## Outdoor lighting handover

Existing Home Assistant fallback automations stay enabled until a supervised
handover. New Red Queen rules are opt-in and default to disabled.

For sites with existing overlapping automations, configure their actual entity
IDs and guarded lights in the local `wnhf/smart_living.yaml` before enabling
native Red Queen rules, for example:

```yaml
fallback_interlocks:
  automation.example_outdoor_on:
    - light.example_outdoor
  automation.example_outdoor_off:
    - light.example_outdoor
```

A configured fallback that is on, missing, unknown or unavailable blocks
overlapping native scene dispatch. Only an explicit off state releases that
interlock. Display-name changes do not affect it; entity ID changes require
updating the configuration. Fresh installations without fallback automations
can omit this optional mapping. Red Queen never toggles the fallback itself.

Previously selected direct lights keep their registry binding while providers
start; actual dispatch still requires an available and eligible light.
Installing 1.2 does not automatically enable new external light rules.

## Acceptance status

Offline site backup staging, 245 Red Queen entity identities and 36 device
identities, rollback-copy consistency, isolated scoped Home Assistant boot,
dashboard/Smart Living storage checks and synthetic scheduler tests were
successful on 2026-11-09. The scoped boot excluded other integrations and
does not establish physical device operation or full site compatibility.

See `docs/RED_QUEEN_1_2_SITE_STAGING.md`,
`docs/RELEASE_NOTES_1.2.0-rc1.md` and
`docs/RED_QUEEN_1_2_CUTOVER_CHECKLIST.md` in the repository root.
