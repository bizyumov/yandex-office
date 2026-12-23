# Changelog

All public `yandex-office` skill releases use the `YYYY.M.D` version format.

## 2026.12.23

### Fixed

- Telemost mail retrieval uses standard IMAP subject search with UTF-8 literals
  and validates sequence-to-message mappings before advancing the cursor.
  Partial fetches and account failures are reported instead of being counted as
  successful retrievals.
- Managed HTTP calls mark a token rejected by HTTP `401` as bad before trying
  another eligible token. HTTP `403` tries other eligible tokens without
  invalidating the rejected token; if access is still denied, the client reports
  the provider's error.
- OAuth screen-code authorization records the exact scopes requested and stores
  the grant reported by Yandex. If Yandex omits `scope`, the client uses the
  recorded request rather than the current app catalog. Token selection respects
  the stored grant.
- Telemost organization settings use their documented permissions instead of
  conference permissions.

### Added

- Linked the guide for finding and verifying documents on large Yandex Disks
  from the main skill reference map.

## 2026.10.20

### Fixed

- Replaced the shared deterministic token staging path with per-write private
  temporary files in the target directory, so stale residue and overlapping
  writers no longer raise `FileExistsError`.
- Serialized complete token read-modify-write transactions with a private
  per-token lock file, preventing concurrent health, migration, import, and
  account metadata updates from overwriting one another.
- Preserved atomic replacement, data and directory fsync, `0600` token/temp/lock
  modes, and cleanup limited to the current writer's temporary file.

## 2026.6.12

### Added

- Added canonical `disk/scripts/disk.py` command surface with `list`,
  `download`, `upload`, `import-url`, `share`, `manage`, and `s3-upload`
  subcommands.
- Added authenticated `disk:/` and `app:/` listing through `disk.py list` with
  JSON/JSONL output, paging, recursive traversal, and stable public/share
  metadata keys.
- Added authenticated private `disk:/` and `app:/` file downloads through
  `disk.py download`.
- Added selected private materialization from JSON/JSONL manifests, preserving
  paths relative to an explicit private source root.
- Added public-folder materialization: `--materialize-dir` preserves the public
  folder wrapper, while `--flatten-single-root` implies materialization and
  omits only that wrapper. Public file links tolerate both flags and report that
  folder mode was not applied.
- Added `disk.py import-url` for managed-auth URL import into `disk:/` or proven
  `app:/` paths, with source URL redaction and operation polling.
- Added optional `disk.py s3-upload` for S3-compatible Object Storage staging
  plus Disk upload-from-URL import. The helper imports `boto3` only when
  invoked, uses managed Disk auth, reads non-secret S3 settings from `disk.s3`
  or CLI overrides, leaves S3 credentials to the boto3 runtime, redacts
  presigned URLs, exposes transfer concurrency controls, verifies S3 and Disk
  metadata size, reports absent provider hashes as `hash_status: not_provided`,
  and deletes S3 objects by default.
- Set the default optional S3 staging bucket to `yandex-office`; live
  verification can override it with the deployment bucket used for the test.
- Added Disk CRUD helpers and CLI coverage for `mkdir`, `copy`, `move`, and
  `delete` on both `disk:/` and `app:/` surfaces through `disk.py manage`.
- Added Calendar attachment handoff metadata to published uploads:
  `{fileName, url, size}`.

### Changed

- Updated Disk capability metadata for private download, copy, move, delete,
  upload-from-URL, operation polling, and separate `disk:/` versus `app:/`
  method ids.
- Updated Disk docs, API reference, capability metadata, and release metadata to
  the `2026.6.12` dated release.
- Refactored Disk business logic out of script files into
  `disk/lib/api.py` (`DiskApi` provider calls) and `disk/lib/workflows.py`
  (`DiskRead`, `DiskWrite`, `DiskShare`, `YandexDisk`). Script files are now
  command adapters over `disk/lib/cli.py`.
- Updated the S3 helper to auto-create Disk parent folders before URL import by
  default, matching direct upload ergonomics; `--no-create-parents` preserves
  strict existing-parent behavior.
- Removed automatic dispatch-time import of the legacy Disk env-token path;
  managed auth token files remain the runtime path.
- Verified `disk/requirements.txt` remains core-only (`requests`); `boto3` is
  intentionally an opt-in dependency for the S3 helper instead of a base
  requirement.
- Verified `references/yandex-service-reference.md` and
  `references/yandex-oauth-scopes.json` already contain the required Disk
  `cloud_api:*` scopes; no `yadisk:disk` behavior is used.

### Live Results

- Primary archive fixture `gitea-20260611T010009Z.tar.gz` (1,039,233,346
  bytes, SHA-256
  `53b2f234276b70cc55977d8b5635752cbcb7f8c32e7b2ebf2a0cfb40d6eefe44`).
- Direct `disk:/` upload through `disk.py upload`: two attempts were
  stopped incomplete after poor observed progress. The exact public CLI attempt
  reached 322,174,976 bytes (31.00%) after 2,237 s at 140.6 KiB/s average,
  with an 83.0 min ETA remaining; no completed large direct timing is claimed.
- S3-mediated `disk:/` upload through `disk.py s3-upload`: 100.215 s
  total, 9.890 MiB/s effective; S3 upload phase was 85.432 s, Disk import phase
  14.524 s, and the S3 staging object was deleted after import.
- App-folder smoke fixture `bamboo_webinar_20260318.webm` (17,990,832 bytes).
- Direct `app:/` upload through `disk.py upload`: 140 s,
  0.123 MiB/s.
- S3-mediated `app:/` upload through `disk.py s3-upload`: 6.239 s
  total, 2.750 MiB/s effective; provider accepted the presigned object URL and
  S3 cleanup succeeded.
- The original direct upload path remains one Disk upload-link request plus one
  file-body `PUT`; S3 is an optional transport, not the default.

### Known Limitations

- Disk upload-from-URL requires a direct downloadable object URL when byte
  identity matters. Live testing showed that passing a Disk public share page
  imports the share-page HTML instead of the shared file bytes.
- The `public_calendar/v1/disk` surfaces remain excluded: managed OAuth probes
  returned 403 for available accounts, so this release implements only the
  standard Disk-side public-link handoff needed by attachment consumers.

### Verification

- `/usr/bin/python3 -m pytest -q disk/scripts/test_download.py`
- `/usr/bin/python3 -m pytest -q`
- `/usr/bin/python3 -m py_compile $(rg --files -g '*.py')`
- `/usr/bin/python3 capabilities/audit-method-auth.py`
- `/usr/bin/python3 capabilities/validate.py`
- `git diff --check`
- live managed-auth Disk CRUD, listing, private download, public-folder
  materialization, attachment handoff, URL import behavior, S3 transport, and
  cleanup checks on `disk:/` and `app:/`

## 2026.08.31

### Changed

- Moved managed OAuth token files and pending screen-code state to the standard
  per-user secret directory at `~/secrets/yandex-office`.
- Added canonical-first authorization checks with automatic one-time migration
  from the legacy `{data_dir}/auth` location and a token-safe success warning.
- Stopped creating new legacy auth directories during runtime bootstrap.

### Verification

- focused RED/GREEN migration tests
- full `scripts/test_regression.sh` suite
- method-auth capability audit and validation

## 2026.05.27

### Added

- Added Yandex OAuth screen-code authorization with PKCE through
  `oauth_setup.py --code-flow start` and `--code-flow complete`.
- Stored pending screen-code authorizations in one ordered registry at
  `{data_dir}/auth/oauth-code-flow.json`.

### Changed

- OAuth completion now prints a token-safe JSON report with requested/saved
  account, verified email, app/client id, app coverage, and token path.
- Managed token import uses one routing rule for all OAuth token intake:
  existing verified-email account wins; otherwise explicit `--account`;
  otherwise derive an alias from verified email.

### Verification

- `python3 -m pytest -q`
- `python3 -m py_compile $(rg --files -g '*.py')`
- `python3 capabilities/audit-method-auth.py`
- `python3 capabilities/validate.py`
- `git diff --check`
- live read-only Mail and Calendar smoke checks with configured token files

## 2026.05.26

### Fixed

- Kept named Mail filters authoritative when `--filter NAME` is present:
  `--sender`, `--subject`, `--since-date`, and `--before-date` are ignored
  instead of mutating the configured filter or disabling normal cursor
  persistence.
- Removed legacy `oauth_setup.py --service`, `--client-id`, and `--scope`
  planning flags. OAuth URL generation now uses configured `--app` catalog
  entries, while plain `--from-env` remains the import path for supplied
  tokens.

### Changed

- Added OR-style Mail filters with `mail.filters.<name>.any`, preserving one
  logical output directory while tracking stable per-branch `sha256` cursors in
  normal Mail state.
- Mail fetch now preserves full MIME body content as `email_body.txt` and/or
  `email_body.html`, saves attachments and inline file assets, and records
  body/attachment metadata in `meta.json`.
- Replaced the old link-extraction dry-run workflow with
  `--dry-run --preview-body` for in-memory body previews without incoming-file
  writes.

### Verification

- `python3 -m pytest -q common/tests/test_oauth_setup.py mail/scripts/test_fetch_emails.py`
- `python3 -m py_compile $(rg --files -g '*.py')`
- `python3 capabilities/audit-method-auth.py`
- `python3 capabilities/validate.py`
- `python3 -m pytest -q`
- `bash scripts/test_regression.sh`
- managed-auth live no-match Mail probes with the configured live data directory

## 2026.05.25

### Fixed

- Removed the custom-token permissions prompt from managed OAuth import.
  Unknown OAuth `client_id` values now create agent-local app definitions only
  after live Yandex OAuth client metadata returns app scopes and name.
- Switched live OAuth app metadata lookup to the documented client-info JSON
  endpoint, `https://oauth.yandex.com/client/{client_id}/info?format=json`, as
  the only source of truth for unknown `client_id` scopes, using one plain
  unauthenticated request with no retries or alternate sources.
- CAPTCHA JSON during unknown-client import now writes an explicit
  `scopes: ["unresolved"]` agent-local marker with a warning; managed auth must
  resolve that marker from Yandex before actual API use.
- Blocked unknown-client token import before token/config writes when live OAuth
  client metadata fails for non-CAPTCHA reasons or does not include scopes.
- Restored service-less agent-local OAuth app definitions as valid low-level
  `client_id` matches during service-specific token import and dispatch.
- Removed account-password and side-secret SMTP send paths from the documented
  and implemented Mail send flow.
- Removed IMAP-scope fallback as SMTP send authority; SMTP send now requires
  managed coverage from the configured SMTP send app.

### Changed

- Added the `mail-smtp` OAuth app for Yandex Mail SMTP send.
- Refreshed Mail capability evidence for `mail:smtp` SMTP authenticate/session
  and send behavior after outgoing SMTP ports became available.
- Updated Mail and release docs to route SMTP send through managed OAuth and
  keep low-level unknown-`client_id` resolution rules in
  `references/yandex-office-extension.md`.

### Verification

- `python3 -m py_compile common/oauth_apps.py common/oauth_token_import.py scripts/oauth_setup.py common/tests/test_oauth_setup.py common/tests/test_api_runtime.py common/tests/test_config_auth.py`
- `python3 -m pytest common/tests/test_oauth_setup.py common/tests/test_api_runtime.py common/tests/test_config_auth.py`
- live token onboarding through `scripts/oauth_setup.py --from-env`
- live Mail SMTP auth/send probes and CLI send/reply/header roundtrip checks
- `git diff --check`

## 2026.05.19

### Fixed

- Replaced the rejected import bootstrap detour with direct file-relative
  `sys.path.insert(...)` setup in the affected command, library, and test files.
- Removed `PYTHONPATH` re-exec bootstraps, `importlib.util` loading, and the
  unapproved standalone Calendar package split.
- Renamed the Calendar sub-skill directory to `calendars/` and restored normal
  `calendars.lib.client` imports to avoid Python standard-library `calendar`
  shadowing.
- Added a complete root `config.agent.schema.json` for local agent config and
  a local Calendar event time preference through `calendar.timezone` or
  `calendar.utc_offset`.
- Calendar create-event now accepts the local time preference when CLI
  `--timezone` / `--utc-offset` is omitted, keeps CLI override precedence, and
  rejects Calendar time preference in root `config.skill.json`.

### Changed

- Aligned `VERSION`, root skill metadata, touched sub-skill metadata, and README
  release summary to `2026.05.19`.
- Documented Calendar time-context instructions in `calendars/calendar.md`.
- Broadened `references/managed-auth-extension.md` into
  `references/yandex-office-extension.md`, a single extension guide covering
  managed auth, script import bootstrap, and local agent-config schema rules.
- Marked legacy top-level Mail filter fields as deprecated in favor of
  `mail.filters.<name>`.

### Verification

- `python3 -m py_compile $(rg --files -g '*.py')`
- direct `--help` smoke tests for Calendar, Disk, Forms, Mail, OAuth, Telemost,
  and Tracker command entrypoints from outside the repo root
- `config.agent.schema.json` and `config.agent.example.json` JSON parse checks
- source scan confirming no `PYTHONPATH` re-exec, `importlib.util` loader usage,
  or rejected standalone Calendar package references
- `python3 -m pytest calendars/scripts/test_create_event.py -q`
- `python3 -m pytest common/tests/test_agent_config_schema.py -q`
- full `pytest` with one existing `datetime.utcnow()` deprecation warning
- `python3 capabilities/audit-method-auth.py`
- `git diff --check`

## 2026.05.18

### Fixed

- Integrated the still-valid PR #32 consultation provisioning fixes from Sergey
  Pimenov on top of current managed-auth architecture.
- Made Calendar Telemost event creation require explicit user time context via
  `--timezone` or `--utc-offset`, with UID reuse and Telemost link reuse for
  repeat provisioning runs.
- Preserved existing Calendar attachment upload behavior while allowing
  existing Telemost conferences to be updated before writing the Calendar event.
- Stopped Telemost conference create/update writes from doing implicit
  post-write reads; explicit `get_conference()` remains the read/hydration path.
- Taught Telemost processing to read Mail filter output under
  `incoming/<filter>/<email-dir>/meta.json` and to pass the processing runtime
  data directory into recording downloads.
- Replaced the Calendar list-events path's use of the deprecated `caldav`
  `date_search()` helper with the supported `Calendar.search()` surface while
  keeping the `calendar.caldav.report.date_search` capability id for the
  underlying CalDAV REPORT operation.

### Changed

- Extended the method-auth audit to fail on production `_call_api` usage and to
  print warnings when decorated API calls are hidden behind deep local wrappers.
- Aligned `VERSION`, root skill metadata, README release summary, and touched
  sub-skill metadata to `2026.05.18`.

### Verification

- `python3 -m pytest calendars/scripts/test_create_event.py -q`
- full `pytest` with one existing `datetime.utcnow()` deprecation warning
- `python3 capabilities/audit-method-auth.py`
- `git diff --check`

## 2026.05.16

### Fixed

- Completed PR 42 account/Mail/auth scope for #31, #40, and #48.
- Made `oauth_setup.py --accounts list` the agent-facing account discovery
  helper. It prints managed account aliases only, one per line.
- Made `oauth_setup.py --account <alias>` the compact account capability
  helper. It creates or updates the local account handle and prints JSON with
  `alias`, optional `email`, and `apps`.
- Added app coverage to account summaries. `apps` maps stored token `client_id`
  values to configured app IDs such as `mail-readonly` or custom labels such as
  `custom(scope1, scope2)`.
- Fixed `oauth_setup.py --email <email> --account <alias>` so it records email
  on the supplied alias instead of creating a suffixed alias.
- Separated OAuth link generation from account metadata. `oauth_setup.py --app
  <app_id>` prints an approval URL without requiring email.
- Simplified managed token import. `oauth_setup.py --from-env <ENV_VAR>` stores
  by verified Yandex identity; supplied `--email` / `--account` values are
  diagnostics, not storage authority.
- Added Mail `--account`, one-message `--uid`, dry-run `--preview-body`, and
  non-persistent ad-hoc sender/subject/date searches.
- Restored planned Calendar, Contacts, Directory, and Tracker command/API
  shapes as explicitly unimplemented contracts with tracking issues.

### Changed

- Updated root and sub-skill agent-facing docs to use account-first routing,
  app-aware account summaries, and full
  `python3 <full-path-to-yandex-office>/...` command paths.
- Reworked root `SKILL.md` into a first-read router with a top document map,
  no Markdown tables, current OAuth app selector, and a link to the low-level
  managed-auth extension reference.
- Aligned `VERSION`, root skill metadata, README release summary, and touched
  sub-skill metadata to `2026.05.16`.

### Verification

- `python3 capabilities/audit-method-auth.py`
- focused account/Mail/docs/runtime pytest suite
- full `pytest` with one existing `datetime.utcnow()` deprecation warning
- `scripts/test_regression.sh`
- `git diff --check`

## 2026.05.04

### Changed

- clarified root, Calendar, Forms, and Tracker documentation around managed-auth
  account aliases and OAuth app selection
- removed stale Calendar command examples that exposed internal data-dir
  placeholders instead of the normal current-CWD runtime model
- documented the supported managed-auth method declaration surface for agents
  extending Yandex API scripts

### Verification

- `python3 capabilities/audit-method-auth.py`
- focused GH41 pytest suite: 147 passed
- full `pytest`: 153 passed, 1 existing deprecation warning
- JSON parse, privacy scan, release metadata check, docs account-inventory
  scan, S1-S15 inspection, and `git diff --check`

## 2026.05.03

### Fixed

- routed Mail IMAP authenticate, select, search, and fetch runtime calls through
  `YandexApiContext` decorator dispatch instead of passing raw token arguments
  or bypassing decorated method auth
- routed Disk directory creation through the shared `request_json` helper while
  preserving idempotent 409 handling
- added shared non-JSON response handling for Calendar CalDAV event PUT so
  dispatch only marks tokens good after accepted response statuses
- skipped token entries with `bad_at` during candidate ordering and rejected
  token objects that contain both `good_at` and `bad_at`

### Changed

- Disk scripts now silently digest `YANDEX_DISK_TOKEN` into managed auth before
  operations, ignore it when that token is already stored for the selected
  account, and never use it as a raw Authorization fallback

### Verification

- `pytest common/tests/test_api_runtime.py disk/scripts/test_download.py calendars/scripts/test_create_event.py mail/scripts/test_fetch_emails.py`
- `python3 capabilities/audit-method-auth.py`

## 2026.04.26

### Changed

- moved account inventory to managed auth and kept agent config focused on app
  definitions and agent-specific settings
- added decorator-declared method auth metadata for current-used runtime API
  methods and a capability audit for decorator drift
- added shared decorator dispatch for method-aware token selection, token-level
  `good_at` / `bad_at`, and blocked-method feedback
- normalized managed credential records around verified `client_id` bindings and
  removed new writes of legacy service-token metadata
- converted legacy service token entries during stateless script runs that
  touch them, including explicit and dispatch-time `YANDEX_DISK_TOKEN` import
- centralized JSON response handling so only `403 ForbiddenError` rejects a
  token candidate; other provider errors pass through with exact payload data
- updated docs for token-backed accounts, config-backed app definitions,
  method decorators, feedback categories, and Disk env-token conversion

### Verification

- `pytest common/tests/test_api_runtime.py common/tests/test_config_auth.py common/tests/test_oauth_setup.py`
- `python3 capabilities/audit-method-auth.py`
- `python3 -m py_compile common/api.py common/auth.py common/config.py common/oauth_apps.py scripts/oauth_setup.py capabilities/audit-method-auth.py`

## 2026.04.20

### Changed

- extracted the Cloud sub-skill into the private standalone `yandex-cloud`
  skill repo and removed Cloud from the yandex-office sub-skill surface
- expanded Mail capability coverage from the fetcher path to the RFC-derived
  IMAP command surface, including session, mailbox lifecycle, message read,
  message mutation, and UID command variants
- added SMTP session command rows alongside SMTP send while preserving the
  `bizyumov@yandex.ru` recipient allowlist for live send probes
- updated the Mail probe to execute generic IMAP commands against temporary
  probe mailboxes and cache unreachable SMTP network results

### Findings

- Yandex IMAP accepted all tested IMAP commands with both `mail:imap_ro` and
  `mail:imap_full`, including mailbox and message mutation commands.
- SMTP remains `unclear_needs_retest` from this host because
  `smtp.yandex.com:465` is unreachable.

### Verification

- `python3 capabilities/probe.py --service mail`
- `python3 -m py_compile capabilities/probe.py capabilities/validate.py`

## 2026.04.19

### Changed

- added generated capability-matrix coverage for Calendar CalDAV, Contacts
  CardDAV, and Mail IMAP methods
- added generic capability probe execution for DAV requests, IMAP XOAUTH2, SMTP
  XOAUTH2, OAuth-account discovery, and inconclusive network failures
- recorded service-specific probe notes for Calendar, Contacts, and Mail in
  `capabilities/README.md`
- recorded protocol-level upstream sources for Calendar, Contacts, and Mail:
  Yandex endpoint/OAuth docs plus WebDAV, CalDAV, CardDAV, IMAP, SMTP, SMTP
  AUTH, and OAuth SASL RFCs
- added Calendar, Contacts/CardDAV, and SMTP endpoint configuration to
  `config.skill.json`

### Verification

- `python3 capabilities/probe.py --service calendar`
- `python3 capabilities/probe.py --service contacts`
- `python3 capabilities/probe.py --service mail`
- `python3 -m py_compile capabilities/probe.py capabilities/validate.py`
- JSON parse check for `methods.json`, `matrix.json`, `method-scope-map.json`,
  and raw probe artifacts

## 2026.04.15

### Changed

- replaced the shipped root config template with `config.skill.json`
- removed skill-root bootstrap copying into mutable `config.json` and kept `config.json` only as a legacy fallback during loading
- switched OAuth app planning to a single config-driven catalog under `oauth_apps.catalog`
- marked default preconfigured apps directly in catalog entries with `is_default: true`
- sorted the OAuth app catalog keys strictly alphabetically
- updated OAuth and Disk docs to reference the config-driven default-app model

### Fixed

- `oauth_setup.py` now verifies pasted tokens through `https://login.yandex.ru/info?format=json`
- token onboarding now binds tokens to accounts by verified token email and creates the account when none exists yet
- token onboarding now records returned `client_id` metadata and warns instead of hard-rejecting non-standard app matches
- custom app tokens can now be saved even when the operator skips the optional permissions note
- OAuth app selection no longer depends on hardcoded scope catalogs in code
- Disk scripts no longer depend on duplicated hardcoded read/write scope constants

### Verification

- `pytest common/tests/test_config_auth.py common/tests/test_oauth_setup.py`
- `python3 -m py_compile common/oauth_apps.py scripts/oauth_setup.py disk/scripts/download.py disk/scripts/upload.py disk/scripts/share.py`
- `rg -n "DEFAULT_SCOPES|default_scopes\\(|DISK_WRITE_SCOPES|DISK_READ_SCOPES|SERVICE_SCOPES|service_defaults"`

## 2026.04.10

### Changed

- established flat mail filter configuration under `mail.filters.<name>`
- reserved `default` for ad-hoc runtime-only mail queries
- upgraded legacy `mail.filters.sender` handling to the `telemost` filter
- documented the shared config flow: `config.json` -> `{data_dir}/config.agent.json` -> `state.json`
- documented the release policy for dated skill releases

### Fixed

- mail bare runs now execute all enabled configured filters
- `--filter NAME` now runs exactly that filter even if disabled
- ad-hoc mail queries now search mailbox history by default instead of inheriting a hidden stored cursor
- per-filter mail state is isolated by filter and mailbox
- saved mail output is separated under `incoming/<filter>/...`
- Yandex IMAP UTF-8 sender/subject searches now use `SEARCH UTF-8` with sequence-to-UID remapping
- heavy dry-run result sets now spill to an ephemeral file with an explicit retention warning

### Migration Notes

- configured mail filters must live directly under `mail.filters`
- `mail.filters.profiles` is removed
- configured filter key `default` must not be used
- use `telemost` as the legacy/base Telemost filter key

### Verification

- `pytest -q mail/scripts/test_fetch_emails.py common/tests`
- `./scripts/test_regression.sh`
- `python3 -m compileall common scripts mail`
- live mailbox checks against a configured test mailbox
