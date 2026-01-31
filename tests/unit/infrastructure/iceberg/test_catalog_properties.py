import unittest

from pydantic import ValidationError

from app.infrastructure.iceberg.catalog_properties import (
    CatalogProperties,
)


class TestCatalogProperties(unittest.TestCase):
    def test_accepts_valid_properties(self) -> None:
        properties = CatalogProperties.model_validate(
            {
                "name": "airline_catalog",
                "warehouse": "s3://analytics-warehouse",
                "catalog_impl": "org.apache.iceberg.aws.glue.GlueCatalog",
                "io_impl": "org.apache.iceberg.aws.s3.S3FileIO",
                "glue_catalog_id": "000000000000",
                "glue_region": "us-east-1",
                "s3_endpoint": "http://localhost:9000",
                "s3_path_style_access": True,
            }
        )

        self.assertEqual(properties.name, "airline_catalog")

    def test_rejects_empty_strings(self) -> None:
        base = {
            "name": "airline_catalog",
            "warehouse": "s3://analytics-warehouse",
            "catalog_impl": "org.apache.iceberg.aws.glue.GlueCatalog",
            "io_impl": "org.apache.iceberg.aws.s3.S3FileIO",
            "glue_catalog_id": "000000000000",
            "glue_region": "us-east-1",
            "s3_endpoint": "http://localhost:9000",
            "s3_path_style_access": True,
        }

        for field in (
            "name",
            "warehouse",
            "catalog_impl",
            "io_impl",
            "glue_catalog_id",
            "glue_region",
            "s3_endpoint",
        ):
            with self.subTest(field=field):
                invalid = {**base, field: ""}
                with self.assertRaises(ValidationError):
                    CatalogProperties.model_validate(invalid)
