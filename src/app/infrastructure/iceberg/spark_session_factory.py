from pydantic import BaseModel, ConfigDict
from pyspark.sql import SparkSession

from app.infrastructure.aws.aws_credentials import AwsCredentials
from app.infrastructure.iceberg.catalog_properties import (
    CatalogProperties,
)
from app.infrastructure.iceberg.spark_properties import SparkProperties
from app.infrastructure.utils.type_visibility import Private


class SparkSessionFactory(BaseModel):
    model_config = ConfigDict(frozen=True)

    spark: Private[SparkProperties]
    catalog: Private[CatalogProperties]
    aws_credentials: Private[AwsCredentials]

    def create_session(self) -> SparkSession:
        builder = self._base_builder()
        builder = self._apply_catalog_config(builder)
        builder = self._apply_s3_config(builder)
        builder = self._apply_retry_config(builder)
        builder = self._apply_classpath_config(builder)
        return builder.getOrCreate()

    def _base_builder(self) -> SparkSession.Builder:
        builder = (
            SparkSession.builder.appName(self.spark.app_name)
            .config("spark.master", self.spark.master)
            .config("spark.ui.enabled", str(self.spark.ui_enabled).lower())
            .config(
                "spark.ui.showConsoleProgress",
                str(self.spark.show_console_progress).lower(),
            )
        )
        return builder

    def _apply_catalog_config(
        self, builder: SparkSession.Builder
    ) -> SparkSession.Builder:
        catalog = self.catalog.name
        builder = (
            builder.config(
                "spark.sql.extensions",
                "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions",
            )
            .config(
                f"spark.sql.catalog.{catalog}", "org.apache.iceberg.spark.SparkCatalog"
            )
            .config(
                f"spark.sql.catalog.{catalog}.catalog-impl", self.catalog.catalog_impl
            )
            .config(f"spark.sql.catalog.{catalog}.io-impl", self.catalog.io_impl)
            .config(f"spark.sql.catalog.{catalog}.warehouse", self.catalog.warehouse)
            .config(
                f"spark.sql.catalog.{catalog}.s3.endpoint", self.catalog.s3_endpoint
            )
            .config(
                f"spark.sql.catalog.{catalog}.s3.path-style-access",
                str(self.catalog.s3_path_style_access).lower(),
            )
            .config(
                f"spark.sql.catalog.{catalog}.glue.catalog-id",
                self.catalog.glue_catalog_id,
            )
            .config(
                f"spark.sql.catalog.{catalog}.glue.region", self.catalog.glue_region
            )
        )
        return builder

    def _apply_s3_config(self, builder: SparkSession.Builder) -> SparkSession.Builder:
        builder = (
            builder.config("spark.hadoop.fs.s3a.endpoint", self.catalog.s3_endpoint)
            .config("spark.hadoop.fs.s3a.access.key", self.aws_credentials.access_key)
            .config("spark.hadoop.fs.s3a.secret.key", self.aws_credentials.secret_key)
            .config(
                "spark.hadoop.fs.s3a.path.style.access",
                str(self.catalog.s3_path_style_access).lower(),
            )
            .config("spark.executorEnv.AWS_REGION", self.aws_credentials.region)
            .config("spark.driverEnv.AWS_REGION", self.aws_credentials.region)
            .config("spark.executorEnv.AWS_DEFAULT_REGION", self.aws_credentials.region)
            .config("spark.driverEnv.AWS_DEFAULT_REGION", self.aws_credentials.region)
            .config(
                "spark.executorEnv.AWS_ACCESS_KEY_ID", self.aws_credentials.access_key
            )
            .config(
                "spark.executorEnv.AWS_SECRET_ACCESS_KEY",
                self.aws_credentials.secret_key,
            )
            .config(
                "spark.driverEnv.AWS_ACCESS_KEY_ID", self.aws_credentials.access_key
            )
            .config(
                "spark.driverEnv.AWS_SECRET_ACCESS_KEY", self.aws_credentials.secret_key
            )
        )
        return builder

    def _apply_retry_config(
        self, builder: SparkSession.Builder
    ) -> SparkSession.Builder:
        catalog = self.catalog.name
        builder = (
            builder.config(f"spark.sql.catalog.{catalog}.cache-enabled", "false")
            .config(
                f"spark.sql.catalog.{catalog}.commit.retry.num-retries",
                str(self.spark.commit_retry_num_retries),
            )
            .config(
                f"spark.sql.catalog.{catalog}.commit.retry.min-wait-ms",
                str(self.spark.commit_retry_min_wait_ms),
            )
            .config(
                f"spark.sql.catalog.{catalog}.commit.retry.max-wait-ms",
                str(self.spark.commit_retry_max_wait_ms),
            )
        )
        return builder

    def _apply_classpath_config(
        self, builder: SparkSession.Builder
    ) -> SparkSession.Builder:
        classpath = self.spark.java_dependencies_classpath
        spark_jars = self.spark.spark_jars
        builder = builder.config("spark.jars", spark_jars)
        builder = builder.config("spark.driver.extraClassPath", classpath)
        builder = builder.config("spark.executor.extraClassPath", classpath)
        return builder
