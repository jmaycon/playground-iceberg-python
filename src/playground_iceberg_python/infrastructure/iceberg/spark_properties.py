from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SparkProperties(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    app_name: str
    master: str
    ui_enabled: bool
    show_console_progress: bool
    java_dependencies: Path
    java_dependency_paths: tuple[str, ...] = Field(default_factory=tuple)

    @model_validator(mode="before")
    @classmethod
    def _pre_construct(cls, data: object) -> object:
        if isinstance(data, SparkProperties):
            return data
        if not isinstance(data, dict):
            return data
        java_dependencies = data.get("java_dependencies")
        if java_dependencies is None:
            return data
        java_dependencies = Path(java_dependencies)
        if not java_dependencies.exists():
            message = f"Spark java_dependencies path not found: {java_dependencies}"
            raise FileNotFoundError(message)
        if not java_dependencies.is_dir():
            message = f"Spark java_dependencies path is not a directory: {java_dependencies}"
            raise FileNotFoundError(message)
        jar_paths = tuple(str(path.resolve()) for path in java_dependencies.glob("*.jar"))
        if not jar_paths:
            message = f"No Spark/Iceberg jars found in {java_dependencies}"
            raise FileNotFoundError(message)
        data = dict(data)
        data["java_dependencies"] = java_dependencies
        data["java_dependency_paths"] = jar_paths
        return data

    @model_validator(mode="after")
    def _post_construct(self) -> "SparkProperties":
        return self
