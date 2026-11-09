# ASK-20 — Design

## Overview

Treat `HERDR_ENV=1` and `HERDR_ENV=true`, together with the `herdr` executable, as definitive evidence for the Herdr TUI adapter. This prevents a TUI-launched coding agent whose marker uses the truthy spelling `true` from falling through to valid desktop probes.

## Architecture

`hr_detect_runtime` is the sole classifier used by the `host-runtime` command. It will check runtime evidence in this order:

1. `HERDR_ENV` equal to `1` or `true` and `herdr` on `PATH` → `herdr-tui`.
2. Otherwise, a reachable `herdr-app` and `hc` → `herdr-desktop`.
3. Otherwise, retain the existing incomplete-desktop `unknown` error or `outside` result.

The same small function exists in the canonical adapter and the two vendored issue-skill copies. Each receives the identical precedence change.

## Components and interfaces

- `skills/lib/host-runtime.sh`: canonical implementation.
- `skills/kp-issue-start/lib/host-runtime.sh` and `skills/kp-issue-finish/lib/host-runtime.sh`: self-contained copies with the same detection behavior.
- `tests/test_host_runtime.py`: contract coverage using stub executables and controlled environment variables.
- `docs/host-runtime.md`: public detection-order contract.

No data models or CLI arguments change. Output keeps the existing normalized JSON envelope.

## Error handling

- A discovered `herdr` executable wins before desktop probes; no desktop error may override it.
- Without `herdr`, incomplete desktop evidence retains `unknown` and `DETECT_FAILED`.
- The `outside` result remains valid when there are no host signals.

## Testing strategy

Add a regression test that exposes both the `herdr` binary and valid desktop binaries while omitting `HERDR_ENV`; it must initially fail with `herdr-desktop`, then pass as `herdr-tui`. Add adjacent isolated tests for desktop, outside, and incomplete desktop classification. Run the focused host-runtime test module plus the complete Python suite and Taskfile dry run.
