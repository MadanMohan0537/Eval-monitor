"""Reproducible synthetic traffic used for demos and validation."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone


INTENTS = ("billing", "shipping", "returns", "account")


def generate_sequential_calibration() -> dict:
    """Frozen clean month plus three seeded regression replays."""
    clean = [0.04, 0.06, 0.05, 0.12, 0.13, 0.05, 0.04, 0.11, 0.06, 0.05,
             0.08, 0.04, 0.03, 0.14, 0.07, 0.05, 0.04, 0.09, 0.06, 0.05,
             0.11, 0.04, 0.05, 0.08, 0.06, 0.03, 0.12, 0.05, 0.04, 0.06]
    regressions = []
    for offset in (0.0, 0.02, -0.01):
        scores = clean[:12] + [0.31 + offset, 0.34 + offset, 0.36 + offset]
        regressions.append({"scores": scores, "regression_start": 12})
    return {"clean_scores": clean, "regression_replays": regressions,
            "candidate_thresholds": [0.1, 0.15, 0.2],
            "target_false_alert_rate": 0.02, "minimum_detection_rate": 1.0}


def generate_bridge_overlap(grader_shift: bool = True) -> dict:
    rows = []
    for index in range(24):
        intent = INTENTS[index % len(INTENTS)]
        old = 0.82 + (index % 3) * 0.04
        new = old - 0.34 if grader_shift else old - 0.01
        rows.append({"event_id": f"bridge-{index:03d}", "intent": intent,
                     "old_score": old, "new_score": max(0.0, new)})
    return {"schema_version": 1, "old_grader": "lexical-v1",
            "new_grader": "lexical-v2-shifted" if grader_shift else "lexical-v2-compatible",
            "rows": rows}


def generate_events(count: int = 800, regression_at: int = 520) -> list[dict]:
    start = datetime(2026, 1, 5, tzinfo=timezone.utc)
    events = []
    for index in range(count):
        intent = INTENTS[index % len(INTENTS)]
        context = {
            "billing": "Invoices are available in Settings Billing for twelve months.",
            "shipping": "Standard shipping arrives within five business days.",
            "returns": "Unused items may be returned within thirty days with receipt.",
            "account": "Account recovery requires a verified email address.",
        }[intent]
        natural_failure = index % 37 == 0
        regression = index >= regression_at and intent in {"shipping", "returns"}
        failed = natural_failure or regression
        response = "I don't know." if failed else context
        events.append({
            "event_id": f"evt-{index:05d}",
            "ts": (start + timedelta(minutes=index)).isoformat(),
            "intent": intent,
            "question": f"What is the policy for {intent}?",
            "context": context,
            "response": response,
            "synthetic_failure": int(failed),
        })
    return events

