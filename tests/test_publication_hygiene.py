import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class PublicationHygieneTests(unittest.TestCase):
    def test_environment_template_has_no_values(self):
        assignments = {}
        for line in (PROJECT_ROOT / ".env.example").read_text(
            encoding="utf-8"
        ).splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue
            name, value = stripped.split("=", 1)
            assignments[name] = value

        self.assertEqual(assignments["KAGGLE_USERNAME"], "")
        self.assertEqual(assignments["KAGGLE_KEY"], "")

    def test_sensitive_local_files_are_ignored(self):
        gitignore = (PROJECT_ROOT / ".gitignore").read_text(encoding="utf-8")
        required_patterns = {
            ".env",
            "kaggle.json",
            "*.key",
            "*.pem",
            ".git-credentials",
            "data/**",
            "results/**",
            "*.keras",
        }

        for pattern in required_patterns:
            with self.subTest(pattern=pattern):
                self.assertIn(pattern, gitignore)

    def test_source_does_not_install_packages_at_runtime(self):
        main_source = (PROJECT_ROOT / "main.py").read_text(encoding="utf-8")
        self.assertNotIn("import subprocess", main_source)
        self.assertNotIn("subprocess.", main_source)


if __name__ == "__main__":
    unittest.main()
