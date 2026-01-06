from pydantic import BaseModel, ConfigDict


class TrinoConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    host: str
    port: int
    user: str
    catalog: str
    schema: str
