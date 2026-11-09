# ASK-20 — Tasks

- [ ] 1. Add a focused detection regression test
  - Stub `herdr`, `herdr-app`, and a reachable `hc`; set `HERDR_ENV=true`.
  - Assert `host-runtime detect` selects `herdr-tui`.
  - _Requirements: 1_

- [ ] 2. Verify the red failure
  - Run the focused regression and confirm the old classifier reports `herdr-desktop`.
  - _Requirements: 1_

- [ ] 3. Correct runtime-detection precedence
  - Accept `HERDR_ENV=true` alongside `HERDR_ENV=1` in the canonical adapter and both vendored copies.
  - _Requirements: 1, 5_

- [ ] 4. Protect adjacent classifications
  - Add isolated tests for desktop-only, outside, and incomplete-desktop behavior.
  - Update the documented detection table.
  - _Requirements: 2, 3, 4_

- [ ] 5. Validate and hand off
  - Run focused and full relevant tests, Taskfile dry run, and static parity checks for the shared detection function.
  - Commit only issue-relevant files and move ASK-20 to `in-review`.
  - _Requirements: 1, 2, 3, 4, 5_
