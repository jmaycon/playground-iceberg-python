import unittest

from app.infrastructure.iceberg.spark_properties import SparkProperties


class TestSparkProperties(unittest.TestCase):
    def test_accepts_valid_properties(self) -> None:
        properties = SparkProperties.model_validate(
            {
                "app_name": "iceberg-app",
                "config": {"spark.sql.extensions": "org.apache.iceberg"},
            }
        )

        self.assertEqual(properties.app_name, "iceberg-app")

    def test_rejects_missing_jars(self) -> None:
        with self.assertRaises(ValueError):
            SparkProperties.model_validate(
                {
                    "app_name": "iceberg-app",
                    "config": {},
                }
            )
