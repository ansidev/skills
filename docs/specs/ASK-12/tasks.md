# Tasks: stabilize Herdr workspace-list verification

- [x] 1. Define parser result semantics with regression tests
  - Add public adapter tests proving that valid absent workspace data returns
    null / `closed: 0`, while malformed data returns
    `WORKSPACE_LIST_PARSE_FAILED`.
  - Assert malformed output never triggers `herdr workspace close`.
  - _Requirements: 1, 2, 3, 6_

- [x] 2. Preserve the three parser outcomes in the finish adapter
  - Update `workspace-id-for-path.sh` to distinguish valid non-match from
    malformed/unsupported input and emit diagnostic context on failure.
  - Update both TUI callers to map the parser’s absence result to their
    existing success envelopes and map parse failures to the typed error.
  - _Requirements: 1, 2, 3, 4, 5_

- [x] 3. Verify the issue slice and repository checks
  - Run focused host-runtime tests, the complete Python suite, and
    `task --dry install`.
  - Review and commit only the issue-relevant implementation, test, and spec
    files; then transition ASK-12 to `in-review`.
  - _Requirements: 1-6_
