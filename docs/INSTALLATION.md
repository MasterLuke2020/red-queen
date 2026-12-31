# Installation and lifecycle — Red Queen 2.0

Use the 2.0.0 stable release only when the matching tag/release has been
explicitly published. Until publication use the [1.2.0 release](https://github.com/MasterLuke2020/red-queen/releases/tag/v1.2.0)
and its matching documentation for production systems.

## Fresh installation (2.0 release line)

Use only the `red_queen` integration:

- Package: `/config/custom_components/red_queen/`.
- Data: `/config/red_queen/`.
- Services: `red_queen.*`.
- One Red Queen config entry. Never install two competing domains.

After the stable release is explicitly published, select that version of
the repository in HACS/Marketplace (subject to availability and compatibility)
or use the verified manual installation archive. A manual installation
requires copying the **complete** integration directory into the HA
configuration tree, after stopping HA and taking a consistent backup.
Do not mix files or overwrite a previous installation's data path.
For a fresh installation there must be no conflicting prior Red Queen or
legacy data/registry identity; if one exists, use the upgrade guide.

Start HA and use **Settings → Devices & services → Add integration → Red Queen**.
Select **Configure** to commission room/semantic objects. The integration
can initialize a managed registry from HA areas/floors; existing manual
registries are not silently adopted. Check logs, config-entry state,
registry validation and source availability. See [configuration](CONFIGURATION.md)
and [Smart Lighting](RED_QUEEN_2_0_SMART_LIGHTING.md).

## Existing installations

Red Queen 1.2.0 already uses the same integration domain but has different
persistent IDs and paths. **Do not install 2.0 over it in place.** Use the
[2.0 migration and rollback guide](RED_QUEEN_2_0_UPGRADE.md). Original
1.0/1.1 installations first need the earlier domain migration to 1.2.0.
Disable automatic updates across the boundary.

## Runtime lifecycle

Before engine/service registration an existing config-entry registry is
checked for compatible ownership and unique-ID prefixes. Runtime then loads
semantic data, discovers providers, initializes Smart Living and registers
the native platforms/dashboard. Invalid source state is diagnosed or
blocked rather than treated as a successful physical command. Automation
listeners are armed after setup; no ON event is replayed at startup.

Reloading the entry removes/re-registers listeners and rebuilds runtime
state from the active configuration and Store. Editor saves do not switch
lights. A full package update requires the normal supervised HA restart.
