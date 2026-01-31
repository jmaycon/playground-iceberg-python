from pydantic import BaseModel, ConfigDict, model_validator

from pydantic import BaseModel, ConfigDict, model_validator

from app.infrastructure.aws.aws_credentials import AwsCredentials
from app.infrastructure.iceberg.catalog_properties import CatalogProperties
from app.infrastructure.iceberg.spark_properties import SparkProperties
from app.infrastructure.iceberg.spark_session_factory import SparkSessionFactory
from app.infrastructure.utils.type_visibility import Private


class IcebergModule(BaseModel):
    model_config = ConfigDict(frozen=True)

    catalog: Private[CatalogProperties]
    spark: Private[SparkProperties]
    aws_credentials: Private[AwsCredentials]
    engine: SparkSessionFactory | None = None

    @model_validator(mode="after")
    def _post_construct(self) -> "IcebergModule":
        engine = SparkSessionFactory(
            spark=self.spark,
            catalog=self.catalog,
        )
        return self.model_copy(
            update={
                "engine": engine,
            }
        )
