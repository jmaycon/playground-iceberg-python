from pydantic import BaseModel, ConfigDict
from typing import Any

from pydantic import BaseModel, ConfigDict
from pyspark.sql import SparkSession

from app.infrastructure.iceberg.catalog_properties import CatalogProperties
from app.infrastructure.iceberg.spark_properties import SparkProperties
from app.infrastructure.utils.type_visibility import Private


class SparkSessionFactory(BaseModel):
    model_config = ConfigDict(frozen=True)

    spark: Private[SparkProperties]
    catalog: Private[CatalogProperties]

    def create_session(self) -> SparkSession:
        builder = self._base_builder()
        builder = self._apply_spark_config(builder)
        return builder.getOrCreate()

    def _base_builder(self) -> SparkSession.Builder:
        return SparkSession.builder.appName(self.spark.app_name)

    def _apply_spark_config(
        self, builder: SparkSession.Builder
    ) -> SparkSession.Builder:
        catalog = self.catalog.name
        for key, value in self.spark.config.items():
            config_key = key.replace("{catalog}", catalog)
            builder = builder.config(config_key, self._format_config_value(value))
        return builder

    def _format_config_value(self, value: Any) -> str:
        if isinstance(value, bool):
            return str(value).lower()
        return str(value)
