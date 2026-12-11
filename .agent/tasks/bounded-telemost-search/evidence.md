# Verification evidence

Contract: [issue #76](https://github.com/bizyumov/yandex-office/issues/76). The runner was Linux with Python 3.14.10. The fixture in `mail/scripts/test_fetch_emails.py` is synthetic; it runs the real Mail and Telemost command entry points and substitutes only the remote IMAP/auth and filesystem runtime setup. Real mailbox payloads, identifiers, private paths and authentication material are not included here.

| Criterion | Verification | Result |
|---|---|---|
| AC1 | `pytest -q mail/scripts/test_fetch_emails.py telemost/scripts/test_telemost.py --tb=short` | PASS: plain `SEARCH CHARSET UTF-8 ALL SUBJECT` with the exact literal bytes, unchanged ASCII search and cursor semantics. |
| AC2 | `test_telemost_fetch_and_archive_survive_search_omission_without_all` | RED with `ALL` alone and a quoted subject: one result instead of two. GREEN with the literal: both originals archived, transcript, summary and recording link retained, and normal repeat downloads nothing. |
| AC3 | `test_cli_reports_account_failure_without_hiding_successful_empty_account` | RED before the change: the CLI exited successfully in each failure fixture. GREEN after: rejected, malformed and interrupted searches and connection failure returned structured failure and exit 1; the other account still completed. A live rejected IMAP login also returned structured failure and exit 1. |
| AC4 | `scripts/test_regression.sh` and live read-only Mail CLI checks | PASS: 215 tests. The final literal implementation found both expected messages against Yandex IMAP using the original cursor, matching an independent date search. Prior live controls exercised a successful current-cursor retry, a reported FETCH disconnect and a correctly reported authentication rejection. |

The full suite initially hit Git's ownership guard in a child test process, because the declared shared checkout has a different owner. A per-command `safe.directory` setting for only that checkout let the unchanged test execute successfully; no global Git setting or file ownership was changed.
