from pydantic import BaseModel, ConfigDict

from app.infrastructure.utils.model_validator import NonEmptyStr
from app.infrastructure.utils.type_visibility import Private


class CatalogProperties(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: Private[NonEmptyStr]
