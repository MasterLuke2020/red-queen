# Red Queen 2.0 release qualification

Stable-source package: **2.0.0**. Publication and any production installation
are distinct approvals. See the [release notes](RELEASE_NOTES_2.0.0.md).

## Verified prior evidence

- Actual 2.0.0-dev0 namespace cutover on one Container site (Core 2026.12.0),
  operator-confirmed functional acceptance, post-cutover registry/residual
  audit and external dashboard identity re-baseline. Coherent rollback kept.
- RC1 source commit `1415bf2f234b93fb9c734fa56860ce922e3000a1`:
  397 source paths and blobs, 196 integration files, 148 tests including
  full candidate package on synthetic cold config/SQLite copy.
- RC1 static checks, hassfest and candidate package workflow: success.
  Package independently reproduced from the exact remote Git commit:
  494416 bytes, SHA-256
  `cf84bb419864358b68bece58b13abeff29b6c490ac3aa104395cdb3768996c31`.
  [RC workflow](https://github.com/MasterLuke2020/red-queen/actions/runs/52758701947).
  RC artifact never tagged or published.

## Stable-source gate

- Verify frozen stable source and 196-file archive from its exact commit,
  repeat build and compare SHA-256. Run full static and synthetic tests and
  hassfest. [Builder](../tools/build_2_0_package.py) creates only local files.
- Review public documentation, matching migration tool version and source
  changes. No physical execution logic should differ from the accepted dev0
  package. No private site configuration or actual registry data in the
  stable tree.
- Explicitly review that final 2.0.0 and RC1 have not been independently
  live-booted in this round; prior dev0 evidence is one site only. No
  universal deployment/database or native Marketplace acceptance claimed.
- Owner authorizes exact final commit and publication. Only after approval,
  promote reviewed main, create new stable tag and GitHub release with
  exact-source archive and checksum. Verify tag, asset and release metadata;
  never overwrite 1.2.0. Stable-source workflow has read-only permissions and
  does not publish. No new HA test container is part of this qualification.
