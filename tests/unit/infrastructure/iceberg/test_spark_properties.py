import tempfile
import unittest
from pathlib import Path

from app.infrastructure.iceberg.spark_properties import SparkProperties


class TestSparkProperties(unittest.TestCase):
    def test_accepts_valid_properties(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            jar_path = Path(temp_dir) / "iceberg-runtime.jar"
            jar_path.write_text("stub jar")

            properties = SparkProperties.model_validate(
                {
                    "app_name": "iceberg-app",
                    "master": "local[*]",
                    "ui_enabled": False,
                    "show_console_progress": False,
                    "java_dependencies": temp_dir,
                    "commit_retry_num_retries": 10,
                    "commit_retry_min_wait_ms": 200,
                    "commit_retry_max_wait_ms": 5000,
                }
            )

            self.assertIn(
                str(jar_path.resolve()), properties.java_dependencies_classpath
            )
            self.assertIn(str(jar_path.resolve()), properties.spark_jars)

    def test_rejects_missing_jars(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            with self.assertRaises(FileNotFoundError):
                SparkProperties.model_validate(
                    {
                        "app_name": "iceberg-app",
                        "master": "local[*]",
                        "ui_enabled": False,
                        "show_console_progress": False,
                        "java_dependencies": temp_dir,
                        "commit_retry_num_retries": 10,
                        "commit_retry_min_wait_ms": 200,
                        "commit_retry_max_wait_ms": 5000,
                    }
                )
