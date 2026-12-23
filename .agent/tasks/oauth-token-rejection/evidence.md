# HTTP credential rejection and resource access denial – verification

Publication target: `fix/76-bounded-imap-search`, PR #77. Baseline: `cd9f99c`. No production credentials or network API mutations were used in acceptance.

- AC1–AC3 RED: `python3 -m pytest -q common/tests/test_api_runtime.py telemost/scripts/test_settings.py` returned 11 failures and 18 passes before the implementation. The same slice returned 29 passes after the runtime and decorator changes. The final regression additionally verifies tokenless 401, transport errors, and the next invocation.
- AC4: `bash scripts/test_regression.sh` returned 258 passes; `python3 -m pytest -q --tb=short` returned 330 passes. Both emitted the existing `datetime.utcnow()` deprecation warning in Forms. `git diff --check` passed.
- AC5 RED: the focused code-exchange import and explicit-grant selection tests both failed on the old behavior. The final tests cover narrower and empty grants, absent scope, malformed scope, legacy and managed selection, and retention through token storage.
- `python3 capabilities/validate.py` passed (317 methods and 32 probe contexts). Regenerating the scope map changed only the two Telemost settings requirements. The static auth audit reported the same five existing unmatched decorators at baseline and candidate: four Directory declarations and `mail.imap.sent_copy`. Neither Telemost settings declaration is in the mismatch set. Historical raw probe rows were not changed.
