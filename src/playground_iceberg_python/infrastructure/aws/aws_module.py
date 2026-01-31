from pydantic import BaseModel, ConfigDict, model_validator

from playground_iceberg_python.infrastructure.aws.aws_credentials import AwsCredentials


class AwsModule(BaseModel):
    model_config = ConfigDict(frozen=True)

    aws_credentials: AwsCredentials

    def __init__(self, aws_credentials: AwsCredentials) -> None:
        super().__init__(aws_credentials=aws_credentials)

    @model_validator(mode="after")
    def _post_construct(self) -> "AwsModule":
        if not self.aws_credentials.region:
            raise ValueError("AWS region must be configured.")
        if not self.aws_credentials.access_key:
            raise ValueError("AWS access key must be configured.")
        if not self.aws_credentials.secret_key:
            raise ValueError("AWS secret key must be configured.")
        return self
