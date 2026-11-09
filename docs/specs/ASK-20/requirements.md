# ASK-20 — Requirements

Source: Kanpal issue ASK-20. Format: EARS.

## User story

As a Kanpal workflow user running Pi in Herdr TUI, I need the host-runtime adapter to select its TUI implementation before desktop evidence, so lifecycle operations run through the host that owns the agent.

## Requirements

1. WHEN `HERDR_ENV` is `1` or `true` and the `herdr` executable is available on `PATH`, including when valid `herdr-app` and `hc` desktop evidence is also available, THEN `host-runtime detect` SHALL report `herdr-tui`.
2. WHEN only `herdr-app`, `hc`, and a successful `hc server status` are available, THEN `host-runtime detect` SHALL report `herdr-desktop`.
3. WHEN no TUI or desktop signals are available, THEN `host-runtime detect` SHALL report `outside`.
4. WHEN desktop-app evidence is incomplete, THEN `host-runtime detect` SHALL preserve its existing `unknown` result with `DETECT_FAILED`.
5. WHEN the shared host-runtime adapter is updated, THEN each vendored `kp-issue` adapter SHALL apply the same detection precedence.

## Constraints and edge cases

- Tests must be hermetic: they control `PATH` and `HERDR_ENV` rather than inheriting host state.
- Detection must remain read-only and keep the normalized one-line JSON envelope.
- The change must be limited to runtime classification and its documentation/tests.
