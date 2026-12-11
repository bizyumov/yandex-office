# Verification evidence

Contract: [issue #76](https://github.com/bizyumov/yandex-office/issues/76). The runner was Linux with Python 3.14.10. The fixture in `mail/scripts/test_fetch_emails.py` is synthetic; it runs the real Mail and Telemost command entry points and substitutes only the remote IMAP/auth and filesystem runtime setup. Real mailbox payloads, identifiers, private paths and authentication material are not included here.

| Criterion | Verification | Result |
|---|---|---|
| AC1 | Mail and Telemost tests | PASS: plain `SEARCH CHARSET UTF-8 ALL SUBJECT` with literal bytes and no server-side UID bound in the UTF-8 path. Existing ASCII search remains unchanged. |
| AC2 | `test_telemost_fetch_and_archive_survive_search_omission_without_all` | RED with `ALL` alone and a quoted subject: one result instead of two. GREEN with the literal: both originals archived, transcript, summary and recording link retained, and normal repeat downloads nothing. |
| AC3 | `test_cli_reports_account_failure_without_hiding_successful_empty_account` | RED before the change: the CLI exited successfully in each failure fixture. GREEN after: rejected, malformed and interrupted searches and connection failure returned structured failure and exit 1; the other account still completed. A live rejected IMAP login also returned structured failure and exit 1. |
| AC4 | `scripts/test_regression.sh` and the ordinary live Mail CLI | CANDIDATE PASS: 230 tests; a live dry run using saved filter state found the previously missed summary without an explicit UID selector or cursor override. Deployment and deployed-revision evidence are separate. |
| AC5 | Batched sequence-resolution tests | RED: one request per result; missing, duplicate and inconsistent mappings were accepted. GREEN: 201 sequence numbers resolved in three requests; malformed or incomplete mappings fail rather than becoming a successful search. |
| AC6 | Lagging subject and partial-download tests | RED: a newer sibling cursor hid the older summary and a partial message advanced state. GREEN: the next normal run recovers the lagging message, leaves the newer cursor intact, and reports a partial download without counting or skipping it. |

The full suite initially hit Git's ownership guard in a child test process, because the declared shared checkout has a different owner. A per-command `safe.directory` setting for only that checkout let the unchanged test execute successfully; no global Git setting or file ownership was changed.

Independent review identified incomplete backfill retry, rejected message-download status and conflicting UID attributes within the same FETCH reply. Five regression cases failed at the reviewed revision; after correction all eight focused cases passed. The candidate dry run against Yandex IMAP also passed after those changes.

A follow-up review identified two quoted/nested FETCH cases. Both new regressions failed before the parser change and passed after it: an embedded word `UID` no longer creates a mapping or invalidates the true outer attribute.

A delimiter review added two more red cases. Top-level FETCH attributes must be separated by a space. An adjacent quoted fragment after a UID and an adjacent UID after a list now both fail validation.
