## Bug Description

Incremental Telemost retrieval can return a recording notice but miss the transcript email for the same meeting. The command can also report zero messages and exit successfully when IMAP connection or search fails.

## Steps to Reproduce

1. In a test mailbox, store a Telemost summary email with a transcript attachment and a recording notice for the same meeting. Configure `telemost` with the Cyrillic subject branches `Конспект встречи` and `Запись встречи`, with the cursor below both UIDs.
2. Reproduce the observed IMAP behavior with a server fixture: a UTF-8 search for the summary subject returns `OK` with an empty result without `ALL`; the same search with `ALL` returns the summary's message sequence number. The recording search returns the notice.
3. Run `python3 mail/scripts/fetch_emails.py --account <alias> --filter telemost`, then `python3 telemost/scripts/process_meeting.py`. Separately, repeat with an IMAP authentication rejection or an interrupted search.

## Expected Behavior

Both originals are archived and the meeting contains the transcript, summary and recording links. Repeating the normal fetch does not duplicate originals. A completed empty search exits successfully; a connection or search failure identifies the affected account and filter in the JSON report and exits nonzero. Other selected accounts are still checked, and the failed account's cursor is not advanced.

## Actual Behavior

Only the recording notice reaches the processor. A connection or search error can produce a zero count and exit code 0, indistinguishable from an empty result to a caller that consumes only JSON and the exit code.

## Environment

- Linux, Python 3.14.10, Yandex IMAP
- Affected revision: `6ca1c46`

## Diagnosis

In one live IMAP session, `SEARCH CHARSET UTF-8 SUBJECT …` returned `OK` with an empty list. `SEARCH CHARSET UTF-8 ALL SUBJECT …`, with the same subject, returned the missing message's sequence number. A separate `FETCH ... (UID)` confirmed its UID. The omission therefore happened before sequence-to-UID conversion, attachment extraction and meeting processing. Repeating the filter from the original cursor reproduced it. The server's internal cause is unknown. Independently, the CLI logs connection/search failures but returns a count of zero in those paths.

## Proposed Solution

Add `ALL` to the existing `SEARCH CHARSET UTF-8` command for non-ASCII criteria and keep the existing `FETCH ... (UID)` mapping and local cursor checks. Do not replace this path with `UID SEARCH` or introduce a new server-side UID window. Leave ASCII search and filter predicates unchanged. Include account/filter/stage failure entries in the JSON report and return nonzero for failed connections or searches without aborting checks of the other accounts.

## Verification

Add a regression that fails when the recording is the only result and passes only when both originals are archived and the transcript is present after the ordinary fetch and processor run. Verify repeat retrieval, a truly empty result, and authentication and search failure paths. Recheck the affected path against Yandex IMAP with the original UID boundary in dry-run mode.
