from pydantic import BaseModel, ConfigDict


class AwsCredentials(BaseModel):
    model_config = ConfigDict(frozen=True)

    region: str
    access_key: str
    secret_key: str
