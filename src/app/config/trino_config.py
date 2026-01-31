from pydantic import BaseModel, ConfigDict, Field

from app.infrastructure.utils.model_validator import NonEmptyStr


class TrinoConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    host: NonEmptyStr
    port: int
    user: NonEmptyStr
    catalog: NonEmptyStr
    schema_name: NonEmptyStr = Field(alias="schema")
