from pydantic import BaseModel, ConfigDict, Field

from app.infrastructure.utils.model_validator import NonEmptyStr


class S3Config(BaseModel):
    model_config = ConfigDict(frozen=True)

    endpoint: NonEmptyStr
    region: NonEmptyStr
    access_key: NonEmptyStr = Field(alias="access_key")
    secret_key: NonEmptyStr = Field(alias="secret_key")
    path_style: bool = True
