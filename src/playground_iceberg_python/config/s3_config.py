from pydantic import BaseModel, ConfigDict, Field


class S3Config(BaseModel):
    model_config = ConfigDict(frozen=True)

    endpoint: str
    region: str
    access_key: str = Field(alias="access_key")
    secret_key: str = Field(alias="secret_key")
    path_style: bool = True
