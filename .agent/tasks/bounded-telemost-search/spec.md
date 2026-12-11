# Prevent silent omissions during incremental mail retrieval

Source contract: [issue #76](https://github.com/bizyumov/yandex-office/issues/76), including the exact submitted text in `revised-issue.md`.

## Scope

Correct the installed Mail fetcher's subject search and its completion signal. An authenticated Yandex mailbox returned an empty success for an unbounded UTF-8 search and returned the expected transcript after adding a UID range. The production symptom was a recording notice without its already available transcript. An operator must not have to supply an exact UID to complete routine retrieval. Do not change credentials, account selection, configured filters, archival rules or schedules.

## Acceptance criteria

- **AC1:** UTF-8 searches submit an explicit inclusive UID range derived from the exclusive cursor and optional upper bound. Use the UID results directly rather than mapping sequence numbers by separate FETCH calls. Preserve each filter criterion, ASCII paths and OR-filter semantics. A range that is empty locally performs no search. Ignore results outside the requested bounds, including the IMAP reversed-range case at the mailbox tail.
- **AC2:** With a test IMAP server that omits an available transcript on unbounded UTF-8 searches and returns both messages on the bounded path, the ordinary configured Telemost fetch and processor produce one meeting with both originals archived, a transcript, a summary and recording links. The next normal pass reports no pending input and does not duplicate the archived originals.
- **AC3:** A successful empty mailbox search remains successful. An authentication failure or rejected, malformed or interrupted search is separately reported in machine-readable output, and the CLI returns nonzero. Continue checking other selected accounts, but do not update a failed account's cursor due to search or connection failure. Keep the existing per-account count fields.
- **AC4:** Run the Mail and Telemost tests and the repository regression suite. Exercise the installed command against the authorized mailbox with the original UID boundary in dry-run mode, compare with an independent date search, and exercise the current cursor and the configured account with a previously observed authentication failure. Publish only source changes, synthetic fixtures and non-productive evidence.
