# Red Queen 2.0 — supervised namespace migration

> **Breaking change in 2.0.0.** Use only the published, verified release.
> A pre-publication branch is not installation approval. The procedures below
> define site-specific acceptance gates for the 2.0 release line.

## Why this is a major version

Red Queen 1.2.0 already uses the integration and service domain `red_queen`,
but retained WNHF-era entity IDs, unique IDs, data directories and Store keys.
2.0 removes that active namespace. It is a coordinated migration, not
a package download or a second integration.

| Identity | 1.2.0 | 2.0 |
|---|---|---|
| Integration and service domain | `red_queen` | unchanged |
| Integration package | `custom_components/red_queen` | unchanged |
| Entity IDs containing the legacy token | e.g. `sensor.wnhf_example` | e.g. `sensor.red_queen_example` |
| Owned unique IDs | `wnhf_…` | `red_queen_…` |
| Semantic data | `/config/wnhf/` | `/config/red_queen/` |
| Dashboard Store | `.storage/wnhf.dashboard` | `.storage/red_queen.dashboard` |
| Smart Living Store | `.storage/wnhf.smart_living` | `.storage/red_queen.smart_living` |
| Smart Lighting editor Store (if present) | `.storage/wnhf.smart_lighting_editor` | `.storage/red_queen.smart_lighting_editor` |

Preserve config-entry ID, registry record IDs, device and area assignments,
hardware/provider bindings, semantic object IDs and supported recorder metadata
primary keys. Entity IDs already free of the legacy token need not change.
Display names change only where the reviewed legacy name is present.
Historical documentation, logs, traces and backups are not active configuration.

## Choose the correct path

- **Fresh install:** see [installation](INSTALLATION.md). Use only the new
  package and new data root; no registry migration is required.
- **1.2.0:** follow this guide, with a complete verified cold backup and
  independent staged conversion. Disable automatic Marketplace/HACS updates.
- **1.0/1.1 or actual `wnhf` integration domain:** do not jump directly to
  2.0. First qualify the earlier [1.2 domain migration](RED_QUEEN_1_2_CUTOVER_CHECKLIST.md)
  using its published source; do not run the old 1.2 installer from the 2.0
  checkout. Confirm a working 1.2.0 installation before proceeding.
- **Already migrated 2.0 development installation:** do not rerun the namespace
  conversion. Verify the current registry, directories, stores and runtime;
  subsequent package replacement requires its own normal maintenance approval.

The cutover was exercised on one Home Assistant Container site, Core
2026.12.0, host network, single config entry, local SQLite Recorder
`home-assistant_v2.db`. Other HA versions, supervised/OS deployments,
external database engines, custom Recorder paths and arbitrary third-party
integrations are not qualified by that result. The public tools fail closed
on many conflicts, but do not infer ownership of every site reference.

## 1. Inventory, review and backup

1. Record the current HA version, installed Red Queen 1.2.0 source, HA
   deployment and actual configuration directory. Retain the old package and
   the HA image or equivalent recovery media. Check free disk space and
   independent console access; arrange physical safety and PLC/native
   automation fallback during the outage. Do not enable new lighting rules.
2. Read the site inventory and classify every legacy-looking foreign entity;
   never assume a name proves Red Queen ownership. Review YAML, Lovelace
   storage, helper definitions, automations, templates, scripts and external
   dashboards/consumers. Dynamic references, sensitive files, databases and
   other integrations require separate review.
3. Stop HA before taking the consistent backup. Back up the entire config
   tree (including hidden `.storage`, SQLite database and any WAL/SHM,
   custom integrations, resources and credentials), with file permissions,
   ownership and symlinks preserved. No other process may write to it.
   Create an independent copy and verify byte/metadata manifests and
   restorability. Do not use an online filesystem copy as the cold backup.

Use an exact reviewed source checkout outside the configuration tree. The
following audit reads text and registry files, not Recorder. Paths are
examples; replace them with your actual **independent cold backup**.

```bash
python3 -B tools/rq_namespace_audit.py --config /path/to/cold-backup --summary
python3 -B tools/rq_namespace_foreign.py --help
python3 -B tools/rq_namespace_plan.py --config /path/to/cold-backup
```

The plan must be `PLAN_ONLY` with no blockers. Retain the full private
report, including file names and before/after hashes; don't publish real
entity IDs or configuration. Check all proposed names, collision counts,
definition evidence and directory/Store moves. A confirmed stale registry row
can be explicitly acknowledged with `--acknowledge-stale ENTITY_ID` only
after proving that it is obsolete; this retains its identity and history
rather than deleting it. Never acknowledge unresolved rows indiscriminately.

**SQLite warning:** `--recorder-read-only` opens SQLite in query-only mode;
WAL-mode SQLite can create or modify WAL/SHM sidecars even with no SQL writes.
Do not use that option against the verified immutable master backup.
Inspect a disposable copy if needed. The stage tool migrates the database
only inside its independent working copy.

## 2. Stage on a copy, never on live configuration

Use Python 3 and PyYAML on the staging host; test the tool and dependencies
before scheduling downtime. The package must be verified against its exact
Git commit/package checksum. Obtain the actual counts from the reviewed local
plan; the example below intentionally uses shell variables, not another
installation's numbers. Set every variable yourself and verify all four
absolute paths are disjoint before running. `STAGE` and `RECEIPT` must not
exist; the receipt contains private entity mappings.

```bash
python3 -B tools/rq_namespace_stage.py \
  --cold-backup "$BACKUP" --stage "$STAGE" \
  --package "$PACKAGE" --private-receipt "$RECEIPT" \
  --expect-rq "$RQ_COUNT" --expect-local "$LOCAL_COUNT" \
  --expect-entity-ids "$ENTITY_ID_COUNT" \
  --expect-unique-ids "$UNIQUE_ID_COUNT" --expect-files "$FILE_COUNT" \
  --confirm-independent-cold-copy
```

The package is the complete `custom_components/red_queen` directory from
the exact 2.0 release source, not the checkout root. The CLI uses the
standard SQLite database filename. Permissions may require a local
administrator to preserve ownership; do not grant world-readable access.
Repeat any specifically reviewed stale-row acknowledgements from the plan.
If any count, file, ownership, schema, collision or integrity check fails,
stop. Resolve the cause rather than disabling a gate.

Expected stage result: `STAGE_READY_NOT_INSTALLED`, no production writes or
container starts; matching registry counts and opaque identities, no active
legacy references in the scanned scope, Recorder metadata primary keys
preserved, no measurement rows rewritten, SQLite quick check PASS.
Check the backup remains intact and review the complete staged diff, not
only the count summary. A lexical scan is not a dependency proof. Verify
external consumers separately.

## 3. Activation and acceptance

Only after a supervised site review, operator approval and an independent
recovery route: stop HA, confirm no other writer, activate the entire
verified configuration together with the new package, and retain the
original configuration and cold backup. Use the supported mount/deployment
mechanism for the installation; no mixed old/new registry, package or
database state. The repository's `rq_namespace_cutover.py` is the narrow
site-tested Docker orchestration, not a universal public installer. Do not
copy someone else's parameters or run it unattended.

Start HA, check the actual integration setup (HTTP API availability alone
is insufficient), logs, identity mapping, friendly names, dashboards, native
entities, scenes, timers, messages, pause/quiet/fallback interlocks and
Recorder history/statistics. Verify external dashboards and custom
automations. Keep previously active safe fallbacks in place; do not use
real lock, garage or cover movements as unattended test commands. A missing
INFO log marker is not a successful runtime test; inspect integration health
and actual state explicitly. Perform attended functional tests in safe
conditions. Do not delete the rollback until accepted.

The 2.0 runtime refuses setup when an existing Red Queen registry has
incompatible unique-ID ownership/prefixes. That is a last-line guard, not a
migration engine, nor proof that every stored file or consumer is compatible.
An automatic HACS/Marketplace update across the boundary is unsupported.

## 4. Rollback

On any blocker, stop HA and restore the **entire** previous 1.2.0 cold
configuration (old integration, old semantic paths, old registry/Stores,
old Recorder database and matching references) using the saved deployment
and image. Preserve the failed stage separately for local investigation.
Restore original permissions and verify HA setup and actual operation.
Do not just reinstall 1.2.0 over migrated registries or merge older DB files.
Restoring the pre-upgrade backup discards changes made since that snapshot;
plan for that before authorizing the outage.

See [Smart Lighting](RED_QUEEN_2_0_SMART_LIGHTING.md) and
[release notes](RELEASE_NOTES_2.0.0.md).
