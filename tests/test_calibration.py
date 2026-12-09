import json
from pathlib import Path
import tempfile
import unittest

from shadowgauge.cli import main
from shadowgauge.monitoring import calibrate_sequential_gate
from shadowgauge.simulation import generate_sequential_calibration


class SequentialCalibrationTests(unittest.TestCase):
    def setUp(self):
        self.study = generate_sequential_calibration()

    def calibrate(self):
        return calibrate_sequential_gate(
            self.study["clean_scores"], self.study["regression_replays"],
            self.study["candidate_thresholds"],
            self.study["target_false_alert_rate"],
            self.study["minimum_detection_rate"])

    def test_selects_lowest_threshold_meeting_both_targets(self):
        report = self.calibrate()
        self.assertTrue(report["accepted"])
        self.assertEqual(0.15, report["selected_threshold"])

    def test_too_sensitive_candidate_exhausts_error_budget(self):
        first = self.calibrate()["candidate_results"][0]
        self.assertEqual(0.1, first["threshold"])
        self.assertGreater(first["false_alert_rate"], first["false_alert_target"])
        self.assertLess(first["error_budget_remaining"], 0)
        self.assertFalse(first["accepted"])

    def test_selected_candidate_detects_every_seeded_regression(self):
        selected = next(item for item in self.calibrate()["candidate_results"]
                        if item["threshold"] == 0.15)
        self.assertEqual(3, selected["detections"])
        self.assertEqual(1.0, selected["detection_rate"])
        self.assertEqual(2, selected["median_detection_delay_windows"])

    def test_no_acceptable_threshold_is_explicit(self):
        report = calibrate_sequential_gate(
            self.study["clean_scores"], self.study["regression_replays"],
            [0.5], 0.02, 1.0)
        self.assertFalse(report["accepted"])
        self.assertIsNone(report["selected_threshold"])

    def test_invalid_study_inputs_fail_closed(self):
        with self.assertRaises(ValueError):
            calibrate_sequential_gate([], self.study["regression_replays"], [0.2])
        with self.assertRaises(ValueError):
            calibrate_sequential_gate(self.study["clean_scores"], [], [0.2])
        with self.assertRaises(ValueError):
            calibrate_sequential_gate(self.study["clean_scores"],
                                      self.study["regression_replays"], [0])

    def test_cli_writes_reproducible_report(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "nested" / "calibration.json"
            self.assertEqual(0, main(["calibration-demo", "--output", str(output)]))
            report = json.loads(output.read_text())
            self.assertEqual(0.15, report["selected_threshold"])
            self.assertTrue(report["accepted"])


if __name__ == "__main__":
    unittest.main()
