# Prevent silent omissions during incremental mail retrieval

Source contract: [issue #76](https://github.com/bizyumov/yandex-office/issues/76), including the exact submitted text in `revised-issue.md`.

## Scope

Correct the Mail fetcher's subject search and its completion signal. An authenticated Yandex mailbox returned an empty success for a UTF-8 subject search without `ALL`; adding `ALL` returned the matching sequence number, confirmed by a separate `FETCH ... (UID)`. The production symptom was a recording notice without its already available transcript. An operator must not have to supply an exact UID to complete routine retrieval. Do not change credentials, account selection, configured filters, archival rules or schedules.

## Acceptance criteria

- **AC1:** Set `imaplib.literal` to the subject's UTF-8 bytes before invoking plain `SEARCH CHARSET UTF-8 ALL SUBJECT`, according to [RFC 3501 §4.3](https://www.rfc-editor.org/rfc/rfc3501.html#section-4.3). Preserve other criteria, ASCII search, existing message bookkeeping and OR-filter semantics. Do not add a UID range for routine searching or switch the UTF-8 path to `UID SEARCH`.
- **AC2:** With a test IMAP server that omits the transcript when the raw UTF-8 subject is quoted, but returns it for the literal subject search, the ordinary configured Telemost fetch and processor produce one meeting with both originals archived, a transcript, a summary and recording links. The next normal pass reports no pending input and does not duplicate the archived originals.
- **AC3:** A successful empty mailbox search remains successful. An authentication failure or rejected, malformed or interrupted search is separately reported in machine-readable output, and the CLI returns nonzero. Continue checking other selected accounts, but do not update a failed account's cursor due to search or connection failure. Keep the existing per-account count fields.
- **AC4:** Run the Mail and Telemost tests and the repository regression suite. Exercise the installed command against the authorized mailbox with the original UID boundary in dry-run mode, compare with an independent date search, and exercise the current cursor and the configured account with a previously observed authentication failure. Publish only source changes, synthetic fixtures and non-productive evidence.
