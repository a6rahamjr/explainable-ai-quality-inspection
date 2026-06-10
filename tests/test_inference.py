import csv
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from src.inference.predict import InspectionReport, QualityInspector


class MeanIntensityModel:
    input_shape = (None, 8, 8, 1)

    def predict(self, images, verbose=0):
        probabilities = images.mean(axis=(1, 2, 3))
        return probabilities.reshape(-1, 1)


class QualityInspectorTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.dark_image = self.root / "dark.png"
        self.bright_image = self.root / "bright.png"

        Image.new("L", (12, 12), color=0).save(self.dark_image)
        Image.new("L", (12, 12), color=255).save(self.bright_image)

        self.inspector = QualityInspector(
            model=MeanIntensityModel(),
            threshold=0.5,
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_inspect_image_maps_probabilities_to_expected_labels(self):
        dark_result = self.inspector.inspect_image(self.dark_image)
        bright_result = self.inspector.inspect_image(self.bright_image)

        self.assertEqual(dark_result.label, "OK")
        self.assertEqual(dark_result.probability_defective, 0.0)
        self.assertEqual(dark_result.confidence, 1.0)

        self.assertEqual(bright_result.label, "Defective")
        self.assertEqual(bright_result.probability_defective, 1.0)
        self.assertEqual(bright_result.confidence, 1.0)
        self.assertEqual(bright_result.image_path, self.bright_image.name)

    def test_directory_inspection_reports_invalid_images_without_stopping(self):
        invalid_image = self.root / "broken.png"
        invalid_image.write_text("not an image", encoding="utf-8")

        report = self.inspector.inspect_path(self.root)

        self.assertEqual(report.inspected_count, 2)
        self.assertEqual(report.error_count, 1)
        self.assertIn("Invalid image file", report.errors[0]["error"])

    def test_report_can_be_saved_as_json_and_csv(self):
        report = InspectionReport(
            results=[self.inspector.inspect_image(self.dark_image)],
            errors=[],
        )
        json_path = report.save(self.root / "report.json", "json")
        csv_path = report.save(self.root / "report.csv", "csv")

        json_data = json.loads(json_path.read_text(encoding="utf-8"))
        self.assertEqual(json_data["summary"]["inspected"], 1)
        self.assertEqual(json_data["results"][0]["label"], "OK")

        with csv_path.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(rows[0]["status"], "ok")
        self.assertEqual(rows[0]["label"], "OK")

    def test_recursive_scan_finds_nested_images(self):
        nested_dir = self.root / "nested"
        nested_dir.mkdir()
        nested_image = nested_dir / "part.jpeg"
        Image.new("L", (10, 10), color=255).save(nested_image)

        direct_paths = self.inspector.collect_image_paths(self.root)
        recursive_paths = self.inspector.collect_image_paths(
            self.root,
            recursive=True,
        )

        self.assertNotIn(nested_image, direct_paths)
        self.assertIn(nested_image, recursive_paths)

    def test_invalid_threshold_is_rejected(self):
        for threshold in (0.0, 1.0, -0.1, 1.1):
            with self.subTest(threshold=threshold):
                with self.assertRaises(ValueError):
                    QualityInspector(
                        model=MeanIntensityModel(),
                        threshold=threshold,
                    )

    def test_missing_input_path_is_reported(self):
        with self.assertRaises(FileNotFoundError):
            self.inspector.inspect_path(self.root / "missing")


if __name__ == "__main__":
    unittest.main()
