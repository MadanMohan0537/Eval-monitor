"""Distribution-shift monitoring with conservative alert gates."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite, log
from statistics import median


def psi(baseline: list[float], current: list[float], bins: int = 5) -> float:
    """Population Stability Index over fixed [0, 1] score bins."""
    if not baseline or not current:
        return 0.0
    epsilon = 1e-6
    def proportions(values: list[float]) -> list[float]:
        counts = [0] * bins
        for value in values:
            idx = min(bins - 1, max(0, int(value * bins)))
            counts[idx] += 1
        return [max(epsilon, count / len(values)) for count in counts]
    expected, actual = proportions(baseline), proportions(current)
    return sum((a - e) * log(a / e) for e, a in zip(expected, actual))


@dataclass
class DriftGate:
    threshold: float = 0.2
    consecutive_required: int = 2
    cooldown_windows: int = 2
    streak: int = 0
    cooldown_remaining: int = 0

    def evaluate(self, score: float) -> bool:
        if self.cooldown_remaining:
            self.cooldown_remaining -= 1
            return False
        self.streak = self.streak + 1 if score >= self.threshold else 0
        if self.streak >= self.consecutive_required:
            self.streak = 0
            self.cooldown_remaining = self.cooldown_windows
            return True
        return False


def calibrate_sequential_gate(clean_scores: list[float], regression_replays: list[dict],
                              candidate_thresholds: list[float],
                              target_false_alert_rate: float = 0.02,
                              minimum_detection_rate: float = 0.8,
                              consecutive_required: int = 2,
                              cooldown_windows: int = 2) -> dict:
    """Choose the least-conservative gate meeting predeclared error and detection targets."""
    if not isinstance(clean_scores, list) or len(clean_scores) < 10:
        raise ValueError("clean replay requires at least ten windows")
    if any(isinstance(score, bool) or not isinstance(score, (int, float))
           or not isfinite(score) or score < 0 for score in clean_scores):
        raise ValueError("window scores must be finite nonnegative numbers")
    if not isinstance(regression_replays, list) or not regression_replays:
        raise ValueError("at least one regression replay is required")
    if not isinstance(candidate_thresholds, list) or not candidate_thresholds:
        raise ValueError("candidate thresholds must be predeclared")
    thresholds = sorted(set(candidate_thresholds))
    if any(isinstance(value, bool) or not isinstance(value, (int, float))
           or not isfinite(value) or value <= 0 for value in thresholds):
        raise ValueError("candidate thresholds must be finite positive numbers")
    if not 0 <= target_false_alert_rate <= 1 or not 0 <= minimum_detection_rate <= 1:
        raise ValueError("rate targets must be between zero and one")
    if (isinstance(consecutive_required, bool) or consecutive_required < 1
            or isinstance(cooldown_windows, bool) or cooldown_windows < 0):
        raise ValueError("gate window settings are invalid")
    normalized = []
    for replay in regression_replays:
        if not isinstance(replay, dict) or set(replay) != {"scores", "regression_start"}:
            raise ValueError("regression replay requires scores and regression_start")
        scores, start = replay["scores"], replay["regression_start"]
        if (not isinstance(scores, list) or not scores
                or isinstance(start, bool) or not isinstance(start, int)
                or not 0 <= start < len(scores)):
            raise ValueError("regression replay bounds are invalid")
        if any(isinstance(score, bool) or not isinstance(score, (int, float))
               or not isfinite(score) or score < 0 for score in scores):
            raise ValueError("window scores must be finite nonnegative numbers")
        normalized.append((scores, start))

    candidates = []
    for threshold in thresholds:
        clean_gate = DriftGate(threshold, consecutive_required, cooldown_windows)
        false_alerts = sum(clean_gate.evaluate(score) for score in clean_scores)
        detection_delays = []
        for scores, start in normalized:
            gate = DriftGate(threshold, consecutive_required, cooldown_windows)
            alerts = [index for index, score in enumerate(scores) if gate.evaluate(score)]
            after = [index for index in alerts if index >= start]
            if after:
                detection_delays.append(after[0] - start + 1)
        false_rate = false_alerts / len(clean_scores)
        detection_rate = len(detection_delays) / len(normalized)
        candidates.append({
            "threshold": threshold,
            "clean_windows": len(clean_scores),
            "false_alerts": false_alerts,
            "false_alert_rate": false_rate,
            "false_alert_target": target_false_alert_rate,
            "error_budget_alerts": target_false_alert_rate * len(clean_scores),
            "error_budget_remaining": target_false_alert_rate * len(clean_scores) - false_alerts,
            "regression_replays": len(normalized),
            "detections": len(detection_delays),
            "detection_rate": detection_rate,
            "minimum_detection_rate": minimum_detection_rate,
            "median_detection_delay_windows": median(detection_delays) if detection_delays else None,
            "accepted": false_rate <= target_false_alert_rate and detection_rate >= minimum_detection_rate,
        })
    accepted = next((item for item in candidates if item["accepted"]), None)
    return {
        "selected_threshold": accepted["threshold"] if accepted else None,
        "accepted": accepted is not None,
        "candidate_results": candidates,
        "policy": {"target_false_alert_rate": target_false_alert_rate,
                   "minimum_detection_rate": minimum_detection_rate,
                   "consecutive_required": consecutive_required,
                   "cooldown_windows": cooldown_windows},
        "interpretation": "Frozen replay calibration only; historical cleanliness does not guarantee a future false-alert rate.",
    }
