# Smart Living and Smart Lighting — Red Queen 2.0

The 2.0 namespace update retains the 1.2 scene editor, scheduler, house
modes, messages and safety rules. Use the new paths and IDs. See
[installation](INSTALLATION.md) first; do not automatically upgrade 1.2.

## Configure sources and interlocks

The optional site configuration is `/config/red_queen/smart_living.yaml`.
Use your own Home Assistant light IDs. Native DALI discovery is optional;
explicit direct sources are listed in `rgbw_entity_ids` (the historical
option name also covers eligible on/off and dimmable lights). Red Queen's
native semantic lights use guarded canonical on/off dispatch rather than
arbitrary RGB/RGBW calls. Check the actual capabilities of each provider.
Do not feed virtual grouping/recursive proxy entities back into Smart Living.

- House mode: home, away, vacation; automatic away is opt-in.
- Manual scene activation requires home mode and reliably inactive quiet
  mode. An unknown/unavailable quiet signal must not be treated as permission.
- Configure `manual_pause_entity_id` and `fallback_interlocks` as applicable.
  For a guarded fallback, only explicit off releases the interlock; on,
  unknown, missing or unavailable blocks overlapping scheduled scene
  dispatch. The integration does not toggle the existing fallback.
- New rules are disabled by default; enabling is a separate attended step.

## Add a scene with the graphical editor

1. In Home Assistant open **Settings → Devices & services → Red Queen →
   Configure → Smart Lighting → Manage lighting scenes → New scene**.
   German UI: **Einstellungen → Geräte & Dienste → Red Queen →
   Konfigurieren → Smart Lighting → Lichtszenen verwalten →
   Neue Lichtszene**.
2. Enter a name, for example "Evening", and optionally a technical ID
   such as `evening`. If omitted, the editor derives one. IDs start with
   a lowercase letter, then lowercase letters, digits or underscores
   (maximum 64 characters); names have 1–80 characters. IDs must be unique.
3. Choose the first eligible light in **First scene light / Erste Leuchte
   der Szene**. For on, use brightness 0–255 only when supported and choose
   RGB or RGBW only if the light provides the corresponding color mode.
   RGB has three channels, RGBW four (each 0–255). For off, leave color and
   brightness unset. Pure semantic on/off lights have no color channels.
4. Save. The editor does not issue a light switching command. Add further
   targets via **Edit existing scene → Add / edit light / Leuchte hinzufügen
   / bearbeiten**. To modify existing values, use **Select scene light to edit
   / Vorhandene Szenen-Leuchte auswählen**. Delete requires confirmation;
   a scene used by a rule cannot be deleted until its dependent rules are
   removed. A scene must have at least one light.
5. Check the scene through the Red Queen dashboard/scene selector, or use
   Developer Tools → Actions → `red_queen.smart_scene_activate` with
   `scene_id: evening` only when you really want to switch those lights.
   Observe actual device response; a service dispatch is not confirmation
   of every physical state.

Limits: GUI Store supports up to 80 scenes and 32 targets per scene.

## Add a scene using YAML only

Before the first successful editor save, the source of scenes and scheduling
rules is the YAML file. Back it up outside the configuration tree, then
edit with File Editor, VS Code or a plain text editor such as nano. Do not
overwrite unrelated settings or duplicate root keys. A minimal **illustrative**
configuration (substitute real approved entities) is:

```yaml
auto_away: false
discover_dali: false
quiet_entity_id: binary_sensor.red_queen_quiet_mode_active
rgbw_entity_ids:
  - light.example_ceiling
  - light.example_rgbw
  - light.example_hall
scenes:
  - id: evening
    name: Evening
    lights:
      light.example_ceiling:
        state: "on"
        brightness: 130
      light.example_rgbw:
        state: "on"
        brightness: 120
        rgbw_color: [10, 4, 0, 100]
      light.example_hall:
        state: "off"
```

A plain RGB source takes `rgb_color: [255, 80, 10]` instead of RGBW;
never use both keys on one target. The optional `transition` attribute
requires a compatible source. Quote "on" and "off" in YAML. Do not put
brightness/color on an off target. Values must match the provider's
supported modes. If the file exists, add entries under its existing
`scenes:` list; keep all existing `automations:` and other settings.

Check YAML syntax and HA configuration; a syntax check does not validate
actual source availability. Reload the integration or perform a controlled
HA restart to read the new configuration. Plan safe downtime; configuration
checks alone do not prove physical behavior. A scene save does not itself
activate the scene.

## When the graphical editor has already been used

The first successful editor save creates
`/config/.storage/red_queen.smart_lighting_editor`. Its complete
`data.scenes` and `data.automations` override the corresponding YAML lists.
Remaining settings stay in YAML. Editing a YAML list now will not change the
active editor lists. Do not create the Store manually if it is absent.

Prefer the GUI. If editing existing Store JSON by hand is necessary:

1. Stop HA and verify it has stopped. Create a full backup, or at minimum
   retain the untouched old Store and YAML plus a verified complete
   configuration rollback. Never edit a live Store.
2. Open the existing file as text. Retain its full HA Store envelope,
   version/key and the `data.schema`, `data.previous` and other fields.
   Append a new scene object inside `data.scenes`; for example:

   ```json
   {
     "id": "evening",
     "name": "Evening",
     "lights": {
       "light.example_ceiling": {"state": "on", "brightness": 130},
       "light.example_hall": {"state": "off"}
     }
   }
   ```

   Use valid JSON commas and double quotes. This is one list item, not an
   entire Store file. Preserve existing rules and their scene IDs. Do not
   change the HA Store key or schema. Update the YAML source allowlist where
   applicable; check real source eligibility.
3. Validate JSON with `python3 -m json.tool <path-to-private-copy> >/dev/null`,
   inspect the diff locally and restore ownership/permissions. Start HA;
   verify the editor, active scene lists, automation bindings and safety
   diagnostics. If invalid, stop HA and restore the exact previous files.

The editor save records one previous snapshot; this is not a substitute for
a complete backup. There is no requirement to keep two concurrent active
scene lists identical. The GUI does not automatically rewrite YAML.

## Add an automation rule

In Smart Lighting choose **Manage automation rules / Automatikregeln
verwalten**, create a rule, select a scene, choose on or targeted off,
trigger (sun/time/state), allowed house modes and quiet policy. Save with
enabled false initially. Test and deliberately enable later.

For YAML-managed scenes, merge rules into the same YAML file. Example:

```yaml
automations:
  - id: example_evening_on
    name: Evening on at sunset
    enabled: false
    scene_id: evening
    action: "on"
    trigger: {type: sun, event: sunset, offset_minutes: 15}
    allowed_modes: ["home"]
    allow_quiet: false
  - id: example_evening_off
    name: Evening off at 23:00
    enabled: false
    scene_id: evening
    action: "off"
    trigger: {type: time, at: "23:00"}
```

HA's local time zone is used. On rules respect permissions, target
availability, manual pause and configured fallback interlocks. Off affects
only the approved lights in that scene; explicit missed-off reconciliation
is opt-in. Do not enable overlapping rules while native HA/PLC fallback remains
responsible for the same lights. Use `red_queen.smart_scenes_snapshot`,
`red_queen.smart_automations_snapshot` and `red_queen.house_mode_snapshot`
for read-only review. Do not publish private output.
