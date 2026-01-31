from pydantic import BaseModel, ConfigDict, model_validator


class CatalogProperties(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    uri: str
    warehouse: str
    catalog_impl: str
    io_impl: str
    s3_endpoint: str
    s3_path_style_access: bool
    jdbc_user: str
    jdbc_password: str

    @model_validator(mode="after")
    def _post_construct(self) -> "CatalogProperties":
        if not self.uri:
            raise ValueError("Iceberg catalog uri must be configured.")
        if not self.warehouse:
            raise ValueError("Iceberg catalog warehouse must be configured.")
        if not self.catalog_impl:
            raise ValueError("Iceberg catalog_impl must be configured.")
        if not self.io_impl:
            raise ValueError("Iceberg io_impl must be configured.")
        if not self.s3_endpoint:
            raise ValueError("Iceberg s3_endpoint must be configured.")
        if not self.jdbc_user:
            raise ValueError("Iceberg jdbc_user must be configured.")
        if not self.jdbc_password:
            raise ValueError("Iceberg jdbc_password must be configured.")
        return self
