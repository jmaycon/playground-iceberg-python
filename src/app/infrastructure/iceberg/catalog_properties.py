from pydantic import BaseModel, ConfigDict, model_validator

from app.infrastructure.utils.model_validator import NonEmptyStr
from app.infrastructure.utils.type_visibility import Private


class CatalogProperties(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: Private[NonEmptyStr]
    warehouse: Private[NonEmptyStr]
    catalog_impl: Private[NonEmptyStr]
    io_impl: Private[NonEmptyStr]
    s3_endpoint: Private[NonEmptyStr]
    s3_path_style_access: Private[bool]
    glue_catalog_id: Private[NonEmptyStr]
    glue_region: Private[NonEmptyStr]

    @model_validator(mode="after")
    def _post_construct(self) -> "CatalogProperties":
        if "GlueCatalog" not in self.catalog_impl:
            raise ValueError("Iceberg catalog_impl must be GlueCatalog.")
        return self
