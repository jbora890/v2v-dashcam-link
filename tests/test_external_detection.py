"""Small, deterministic checks for the public-image benchmark. No downloads required."""

import unittest
from unittest.mock import patch

from Evaluation.external_detection import BenchmarkDetector, Scores, average_precision, f1_interval, match, select


class ExternalDetectionTests(unittest.TestCase):
    def test_sample_does_not_depend_on_archive_order(self):
        files = ["c.jpg", "b.jpg", "a.jpg", "z.jpg"]
        self.assertEqual(select(files, 2), select(files[::-1], 2))
        self.assertEqual(len(set(select(files, 2))), 2)
        with self.assertRaises(ValueError):
            select(files + files, 2)

    def test_highest_score_gets_unique_match_at_inclusive_boundary(self):
        box = (0, 0, 10, 10)
        detections = [("car", .6, box), ("car", .9, (0, 0, 5, 10))]
        self.assertEqual(list(match([box], detections, .5)), [(.9, 0), (.6, None)])
        self.assertEqual(list(match([box], detections, .75)), [(.9, None), (.6, 0)])

    def test_negative_frames_count_and_extra_detections_are_false_positives(self):
        box = (0, 0, 10, 10)
        scores = Scores()
        scores.add([], [])
        scores.add([], [("person", .9, box)])
        scores.add([("rider", box)], [("person", .8, box)])
        scores.add([("pedestrian", box)], [])
        row = scores.summarize()
        self.assertEqual((row["images"], row["tp"], row["fp"], row["fn"]), (4, 1, 1, 1))
        self.assertEqual((row["precision"], row["recall"], row["f1"]), (.5, .5, .5))
        self.assertAlmostEqual(row["ap50"], .5 * 51 / 101, places=6)

    def test_ap_counts_unreached_recall_and_handles_empty_predictions(self):
        self.assertEqual(average_precision([], 1), 0)
        self.assertIsNone(average_precision([], 0))
        self.assertAlmostEqual(average_precision([(.9, True)], 2), 51 / 101)
        self.assertAlmostEqual(average_precision([(.2, True), (.9, False)], 1), .5)

    def test_resampling_whole_images_preserves_identical_rates(self):
        self.assertEqual(f1_interval([(2, 1, 3), (1, 1, 1)]), (.5, .5))
        self.assertEqual(f1_interval([(0, 0, 0)]), (None, None))

    def test_pothole_crop_does_not_change_single_model_comparison(self):
        detector = BenchmarkDetector.__new__(BenchmarkDetector)
        detector.networks = {"pothole_demo.onnx": None}
        detector.first = {}
        with patch("Evaluation.external_detection.Detector.detect", return_value=[]) as detect:
            full = detector.detect("pothole_demo.onnx", None, 640, 480)
            full.append(("pothole", .6, (1, 1, 2, 2)))
            detect.return_value = [("pothole", .7, (2, 2, 5, 5))]
            detector.detect("pothole_demo.onnx", None, 640, 240)
        self.assertEqual(detector.first["pothole_demo.onnx"], [])
