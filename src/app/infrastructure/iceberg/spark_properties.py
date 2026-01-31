from typing import Any

from pydantic import BaseModel, ConfigDict, model_validator

from app.infrastructure.utils.model_validator import NonEmptyStr
from app.infrastructure.utils.type_visibility import Private


class SparkProperties(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    app_name: Private[NonEmptyStr]
    config: Private[dict[str, Any]]

    @model_validator(mode="after")
    def _post_construct(self) -> "SparkProperties":
        if not self.config:
            raise ValueError("Spark config must be configured.")
        return self
