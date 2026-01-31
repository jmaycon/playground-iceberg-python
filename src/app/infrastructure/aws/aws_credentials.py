from pydantic import BaseModel, ConfigDict

from app.infrastructure.utils.model_validator import NonEmptyStr
from app.infrastructure.utils.type_visibility import Private


class AwsCredentials(BaseModel):
    model_config = ConfigDict(frozen=True)

    region: Private[NonEmptyStr]
    access_key: Private[NonEmptyStr]
    secret_key: Private[NonEmptyStr]
