## Bug Description

Incremental Telemost retrieval can return a recording notice but miss the transcript email for the same meeting. The command can also report zero messages and exit successfully when IMAP connection or search fails.

## Steps to Reproduce

1. In a test mailbox, store a Telemost summary email with a transcript attachment and a recording notice for the same meeting. Configure `telemost` with the Cyrillic subject branches `Конспект встречи` and `Запись встречи`, with the cursor below both UIDs.
2. Use a server fixture that returns the recording notice but loses the summary when its Cyrillic subject is sent as a quoted argument. The fixture returns the summary when the client sends `SEARCH CHARSET UTF-8 ALL SUBJECT` with the subject as a literal.
3. Run `python3 mail/scripts/fetch_emails.py --account <alias> --filter telemost`, then `python3 telemost/scripts/process_meeting.py`. Separately, repeat with an IMAP authentication rejection or an interrupted search.

## Expected Behavior

Both originals are archived and the meeting contains the transcript, summary and recording links. Repeating the normal fetch does not duplicate originals. A completed empty search exits successfully; a connection or search failure identifies the affected account and filter in the JSON report and exits nonzero. Other selected accounts are still checked, and the failed account's cursor is not advanced.

## Actual Behavior

Only the recording notice reaches the processor. A connection or search error can produce a zero count and exit code 0, indistinguishable from an empty result to a caller that consumes only JSON and the exit code.

## Environment

- Linux, Python 3.14.10, Yandex IMAP
- Affected revision: `6ca1c46`

## Diagnosis

The original client sends raw UTF-8 between quotes. [IMAP4rev1 §4.3](https://www.rfc-editor.org/rfc/rfc3501.html#section-4.3) restricts quoted strings to 7-bit characters; the byte-counted literal carries the UTF-8 bytes. `CHARSET UTF-8` identifies the encoding, but does not change the quoted-string grammar. During the incident, the unbounded search returned an empty success before any message fetch; adding `ALL` made it return the missing sequence number in the same session. A later live check also returned the expected match using a literal. This does not establish the server's internal cause. Independently, the CLI logs connection/search failures but returns a count of zero in those paths.

## Proposed Solution

Set `conn.literal` to the subject's UTF-8 bytes before issuing plain `SEARCH CHARSET UTF-8 ALL SUBJECT`, keeping any other predicates. `imaplib` sends the literal length and waits for continuation before sending the bytes. Do not use `UID SEARCH`, a new server-side UID window, or a retry by UID as the search fix. Preserve existing message bookkeeping and ASCII search. Include account/filter/stage failure entries in the JSON report and return nonzero for failed connections or searches without aborting checks of the other accounts.

## Verification

Add a regression that fails when the recording is the only result and passes only when both originals are archived and the transcript is present after the ordinary fetch and processor run. Verify repeat retrieval, a truly empty result, and authentication, search and download failure paths. Recheck the ordinary command on the deployed revision without UID selection, a UID override or manual state changes.

## Recurrence addressed by this PR

The installed pre-fix version disconnected during one `FETCH` per SEARCH result. Resolve the sequence numbers in batches of no more than 100 using ordinary IMAP `FETCH` and reject incomplete or inconsistent mappings. A later recording must not move the saved position of a separately searched summary branch. On a partial download, fail the affected account and stop before advancing past the failed message.
