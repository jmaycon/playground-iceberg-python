from pathlib import Path

from pyspark.sql import SparkSession

from playground_iceberg_python.config.iceberg_properties import IcebergProperties


class SparkSessionFactory:
    def __init__(self, properties: IcebergProperties, jars_dir: Path):
        self.properties = properties
        self.jars_dir = jars_dir

    def build(self) -> SparkSession:
        catalog = self.properties.catalog_name
        jar_paths = [str(path.resolve()) for path in self.jars_dir.glob("*.jar")]
        if not jar_paths:
            message = f"No Spark/Iceberg jars found in {self.jars_dir}"
            raise FileNotFoundError(message)
        spark_jars = ",".join(jar_paths)
        classpath = ":".join(jar_paths)
        jdbc_uri = self.properties.spark_jdbc_uri or self.properties.jdbc_uri
        builder = (
            SparkSession.builder.appName("playground-iceberg-python")
            .config("spark.master", "local[*]")
            .config("spark.ui.enabled", "false")
            .config("spark.ui.showConsoleProgress", "false")
            .config("spark.sql.extensions", "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
            .config(f"spark.sql.catalog.{catalog}", "org.apache.iceberg.spark.SparkCatalog")
            .config(f"spark.sql.catalog.{catalog}.catalog-impl", "org.apache.iceberg.jdbc.JdbcCatalog")
            .config(f"spark.sql.catalog.{catalog}.uri", jdbc_uri)
            .config(f"spark.sql.catalog.{catalog}.warehouse", self.properties.warehouse)
            .config(f"spark.sql.catalog.{catalog}.jdbc.user", self.properties.jdbc_user or "")
            .config(f"spark.sql.catalog.{catalog}.jdbc.password", self.properties.jdbc_password or "")
            .config(f"spark.sql.catalog.{catalog}.io-impl", "org.apache.iceberg.aws.s3.S3FileIO")
            .config(f"spark.sql.catalog.{catalog}.s3.endpoint", self.properties.s3.endpoint)
            .config(f"spark.sql.catalog.{catalog}.s3.region", self.properties.s3.region)
            .config(f"spark.sql.catalog.{catalog}.s3.access-key-id", self.properties.s3.access_key)
            .config(f"spark.sql.catalog.{catalog}.s3.secret-access-key", self.properties.s3.secret_key)
            .config(f"spark.sql.catalog.{catalog}.s3.path-style-access", str(self.properties.s3.path_style).lower())
            .config("spark.hadoop.fs.s3a.endpoint", self.properties.s3.endpoint)
            .config("spark.hadoop.fs.s3a.access.key", self.properties.s3.access_key)
            .config("spark.hadoop.fs.s3a.secret.key", self.properties.s3.secret_key)
            .config("spark.hadoop.fs.s3a.path.style.access", str(self.properties.s3.path_style).lower())
            .config("spark.executorEnv.AWS_REGION", self.properties.s3.region)
            .config("spark.driverEnv.AWS_REGION", self.properties.s3.region)
            .config("spark.executorEnv.AWS_DEFAULT_REGION", self.properties.s3.region)
            .config("spark.driverEnv.AWS_DEFAULT_REGION", self.properties.s3.region)
            .config("spark.executorEnv.AWS_ACCESS_KEY_ID", self.properties.s3.access_key)
            .config("spark.executorEnv.AWS_SECRET_ACCESS_KEY", self.properties.s3.secret_key)
            .config("spark.driverEnv.AWS_ACCESS_KEY_ID", self.properties.s3.access_key)
            .config("spark.driverEnv.AWS_SECRET_ACCESS_KEY", self.properties.s3.secret_key)
            .config(f"spark.sql.catalog.{catalog}.cache-enabled", "false")
            .config(f"spark.sql.catalog.{catalog}.commit.retry.num-retries", "10")
            .config(f"spark.sql.catalog.{catalog}.commit.retry.min-wait-ms", "200")
            .config(f"spark.sql.catalog.{catalog}.commit.retry.max-wait-ms", "5000")
        )
        if spark_jars:
            builder = builder.config("spark.jars", spark_jars)
            builder = builder.config("spark.driver.extraClassPath", classpath)
            builder = builder.config("spark.executor.extraClassPath", classpath)
        return builder.getOrCreate()
