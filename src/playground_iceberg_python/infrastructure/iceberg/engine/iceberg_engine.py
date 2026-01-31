from pydantic import BaseModel, ConfigDict


class IcebergEngine(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
