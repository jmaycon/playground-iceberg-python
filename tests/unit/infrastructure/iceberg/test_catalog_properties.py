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
                "namespace": "playground",
                "table": "flight_tickets",
            }
        )

        self.assertEqual(properties.name, "airline_catalog")

    def test_rejects_empty_strings(self) -> None:
        base = {
            "name": "airline_catalog",
            "namespace": "playground",
            "table": "flight_tickets",
        }

        for field in ("name", "namespace", "table"):
            with self.subTest(field=field):
                invalid = {**base, field: ""}
                with self.assertRaises(ValidationError):
                    CatalogProperties.model_validate(invalid)
