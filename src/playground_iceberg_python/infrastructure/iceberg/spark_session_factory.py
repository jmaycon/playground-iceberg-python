from pydantic import BaseModel, ConfigDict
from pyspark.sql import SparkSession

from playground_iceberg_python.infrastructure.aws.aws_credentials import AwsCredentials
from playground_iceberg_python.infrastructure.iceberg.catalog_properties import (
    CatalogProperties,
)
from playground_iceberg_python.infrastructure.iceberg.spark_properties import SparkProperties


class SparkSessionFactory(BaseModel):
    model_config = ConfigDict(frozen=True)

    spark: SparkProperties
    catalog: CatalogProperties
    aws_credentials: AwsCredentials

    def create_session(self) -> SparkSession:
        catalog = self.catalog.name
        jar_paths = tuple(str(path.resolve()) for path in self.spark.java_dependencies.glob("*.jar"))
        spark_jars = ",".join(jar_paths)
        classpath = self.spark.java_dependencies_classpath
        builder = (
            SparkSession.builder.appName(self.spark.app_name)
            .config("spark.master", self.spark.master)
            .config("spark.ui.enabled", str(self.spark.ui_enabled).lower())
            .config(
                "spark.ui.showConsoleProgress",
                str(self.spark.show_console_progress).lower(),
            )
        )
        builder = (
            builder.config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
            .config(f"spark.sql.catalog.{catalog}", "org.apache.iceberg.spark.SparkCatalog")
            .config(f"spark.sql.catalog.{catalog}.catalog-impl", self.catalog.catalog_impl)
            .config(f"spark.sql.catalog.{catalog}.io-impl", self.catalog.io_impl)
            .config(f"spark.sql.catalog.{catalog}.uri", self.catalog.uri)
            .config(f"spark.sql.catalog.{catalog}.warehouse", self.catalog.warehouse)
            .config(f"spark.sql.catalog.{catalog}.jdbc.user", self.catalog.jdbc_user)
            .config(f"spark.sql.catalog.{catalog}.jdbc.password", self.catalog.jdbc_password)
            .config(f"spark.sql.catalog.{catalog}.s3.endpoint", self.catalog.s3_endpoint)
            .config(
                f"spark.sql.catalog.{catalog}.s3.path-style-access",
                str(self.catalog.s3_path_style_access).lower(),
            )
        )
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
            .config("spark.executorEnv.AWS_ACCESS_KEY_ID", self.aws_credentials.access_key)
            .config("spark.executorEnv.AWS_SECRET_ACCESS_KEY", self.aws_credentials.secret_key)
            .config("spark.driverEnv.AWS_ACCESS_KEY_ID", self.aws_credentials.access_key)
            .config("spark.driverEnv.AWS_SECRET_ACCESS_KEY", self.aws_credentials.secret_key)
        )
        builder = (
            builder.config(f"spark.sql.catalog.{catalog}.cache-enabled", "false")
            .config(f"spark.sql.catalog.{catalog}.commit.retry.num-retries", "10")
            .config(f"spark.sql.catalog.{catalog}.commit.retry.min-wait-ms", "200")
            .config(f"spark.sql.catalog.{catalog}.commit.retry.max-wait-ms", "5000")
        )
        builder = builder.config("spark.jars", spark_jars)
        builder = builder.config("spark.driver.extraClassPath", classpath)
        builder = builder.config("spark.executor.extraClassPath", classpath)
        return builder.getOrCreate()
