from pathlib import Path
from pathlib import Path

from pydantic import BaseModel, ConfigDict, model_validator

from app.infrastructure.utils.model_validator import NonEmptyStr
from app.infrastructure.utils.type_visibility import Private


class SparkProperties(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    app_name: Private[NonEmptyStr]
    master: Private[NonEmptyStr]
    ui_enabled: Private[bool]
    show_console_progress: Private[bool]
    java_dependencies: Private[Path]
    commit_retry_num_retries: Private[int]
    commit_retry_min_wait_ms: Private[int]
    commit_retry_max_wait_ms: Private[int]
    java_dependencies_classpath: Private[str | None] = None
    spark_jars: Private[str | None] = None

    @model_validator(mode="after")
    def _post_construct(self) -> "SparkProperties":
        java_dependencies = Path(self.java_dependencies)
        if not java_dependencies.exists():
            message = f"Spark java_dependencies path not found: {java_dependencies}"
            raise FileNotFoundError(message)
        if not java_dependencies.is_dir():
            message = (
                f"Spark java_dependencies path is not a directory: {java_dependencies}"
            )
            raise FileNotFoundError(message)
        jar_paths = tuple(
            str(path.resolve()) for path in java_dependencies.glob("*.jar")
        )
        if not jar_paths:
            message = f"No Spark/Iceberg jars found in {java_dependencies}"
            raise FileNotFoundError(message)
        classpath = ":".join(jar_paths)
        spark_jars = ",".join(jar_paths)
        return self.model_copy(
            update={
                "java_dependencies_classpath": classpath,
                "spark_jars": spark_jars,
            }
        )
