# Red Queen 2.0 release qualification gate

Current candidate: **2.0.0-rc1**, unpublished. Stable remains 1.2.0.
The existing development installation is not an installation of RC1.

## Evidence required before stable publication

- [x] Actual earlier namespace cutover on one Container site and operator
  functional acceptance, post-cutover registry/residual audit, external
  dashboard identity re-baseline and retained rollback.
- [x] Complete pre-candidate Git tree verification (391 tracked files,
  including 196 integration files) and pre-candidate synthetic suite (147).
- [x] Current RC metadata, guarded migration contracts, public upgrade/rollback
  and scene documentation. Candidate synthetic suite (148), including full
  196-file actual candidate package applied to a synthetic independent cold
  backup; no HA boot/device action.
- [ ] Verify the final candidate tree after committing to GitHub and all
  available exact-commit automated checks. Reproducible candidate archive
  and SHA-256 from the exact remote commit, not a local re-created commit.
- [ ] Explicitly review the limitations: no exact RC or final stable HA
  instance boot in this round; earlier development candidate live evidence
  only; no universal deployment/database or native Marketplace acceptance.
  If final-runtime qualification is required, arrange a separately approved
  existing-system maintenance/review, not an automatic production install.
- [ ] Select the final stable version **2.0.0** and freeze its coherent
  manifest, runtime constants, release metadata, tests and package builder.
  Update candidate links/status and historical warnings; rerun exact-source
  verification and archive build. Do not equate an RC artifact with final
  stable bytes.
- [ ] Review the final public tree for site-specific details, credentials,
  sensitive paths, historical instructions, and publication workflow scope.
  Do not promote private site configuration or recovery data to main.
- [ ] Owner authorizes the exact final commit and publication.
- [ ] Only after approval: fast-forward/merge reviewed source to main,
  create a new stable tag and GitHub release with matching SHA-256 and
  notes. Verify target, assets and latest release metadata. Never overwrite
  the existing 1.2.0 tag/release.

The candidate CI builds an artifact, not a tag/release. There is no new
production installation, HA test container, service call, or automatic
release promotion implicit in this gate.
