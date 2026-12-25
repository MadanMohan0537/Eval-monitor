# Existing-project improvement record

## 2026-12-25 — ShadowGauge

- Added paired bridge uncertainty reports and an opt-in promotion hold.
- A 24-event point-compatible fixture is held; a 1,500-event stable synthetic control clears the strict bounds. CI runs the strict CLI demo.
- Marginal bounds assume independent events; live false-hold rates and absent intents remain unverified.
- Next ShadowGauge priority: sentinel intent coverage. Rotation: CaseFoundry (#4).

## 2026-12-09 — ShadowGauge

- Reinspected source, 32 tests, CI, README, architecture, backlog and Project Lab #3 extensions; the existing core workflow was healthy.
- Shipped sequential false-alarm calibration using the production `DriftGate` confirmation and cooldown state machine.
- Added explicit false-alert budgets, regression detection targets, median detection delay, deterministic threshold selection, and fail-closed no-selection behavior.
- On the frozen replay, threshold 0.10 produces one false alert in 30 clean windows (3.33%, above the 2% target); 0.15 produces zero and detects all 3 seeded regressions after a median two windows.
- Added six regression/CLI tests and a CI evidence command; 38 tests pass locally.
- Documented that one synthetic month cannot establish live temporal, seasonal, or segment-level validity.
- No repository was created or renamed. Next project in the rotation: CaseFoundry (#4).
- Next ShadowGauge priority: bridge uncertainty bands, followed by a sentinel intent set.

## 2026-11-23 — ShadowGauge

- Reinspected source, 27 tests, CI, README, architecture, backlog and Project Lab #3 extensions.
- Shipped the grader promotion ledger with immutable bridge hashes and threshold snapshots.
- Added proposed, quarantined, approved, active and superseded transitions; stale and duplicate proposals fail, and SQLite enforces exactly one active grader.
- Added a deterministic quarantine-and-promotion demo, five regression/CLI tests and a CI command; 32 tests pass locally.
- Documented that actor labels and timestamps are self-asserted and that the ledger records authorization intent rather than deploying code.
- No repository was created or renamed.
- Next project in the rotation: CaseFoundry (#4).
- Next ShadowGauge priority: sequential false-alarm control, followed by bridge uncertainty bands.

## 2026-11-07 — ShadowGauge

- Reinspected source, 20 tests, CI, README, architecture, backlog and Project Lab extensions.
- Shipped pre-persistence field allowlisting and typed redaction for common identifiers and credentials.
- Added 1–365 day event-time TTLs, older-database migration, explicit pruning, and retained-byte accounting by data class.
- Added seven privacy/correctness regression tests; 27 tests pass locally.
- Corrected the CI badge to the existing public repository; no repository was created or renamed.
- Next project in the rotation: CaseFoundry (#4).
- Next ShadowGauge priority: bridge promotion ledger, then sequential false-alarm control.

## 2026-10-22 — ShadowGauge

- Inspected source, 13 tests, CI, README, architecture, backlog and project notes.
- Shipped the grader-version bridge with frozen paired overlap and intent coverage checks.
- Added measurement-hold versus product-incident attribution and a reproducible CLI demo.
- Added seven focused tests; 20 tests pass locally.
- No new repository was created.
- Next project in the rotation: CaseFoundry (#4).
- Next ShadowGauge priority: privacy redaction and retention, then bridge promotion state.
