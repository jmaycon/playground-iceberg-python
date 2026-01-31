Playground that wires PySpark + Iceberg to the MinIO + Postgres catalog from `docker-compose.yml`, targeting Iceberg format version 2 with a Java-style Pydantic data model and Spring Boot-like configuration properties (Dynaconf + ApplicationConfig wiring). PySpark drives copy-on-write MERGE upserts; Maven pulls the Iceberg Spark runtime jar.

## Run It
- Start the backing services: `docker compose up -d` (resets Postgres + MinIO to match `application.yml` credentials).
- Pull Iceberg Spark runtime jars: `mvn -f spark-deps/pom.xml dependency:copy-dependencies -DoutputDirectory=../resources/jars`
- Install deps with uv (Python 3.12+): `UV_CACHE_DIR=.uv-cache uv sync`
- Execute via module entrypoint: `PYTHONPATH=src uv run python -m app`

## Configuration
- Settings live in `resources/application.yml` under `flight-tickets.iceberg`, `aws`, and `trino` keys and are loaded via Dynaconf (https://github.com/dynaconf/dynaconf). Spark settings are explicit (including `java_dependencies`), and values are bound explicitly (no `**kwargs`/fallbacks) inside `ApplicationConfig`.
- Avro schema sits under `resources/schemas/avro/FlightTicket.schema.avsc`.
- Sample payloads come from `FlightTicketSample` (deterministic `sample()` or Faker-backed `random_sample()`).
- Validators using `@model_validator(mode="after")` follow the `_post_construct` naming convention.
- Pydantic `BaseModel` parameters should use constraints from `src/app/infrastructure/utils/model_validator.py` (use `NonEmptyStr` or `model_validator.NonEmptyStr`).

## What It Does
- Connects to the JDBC catalog at `postgresql://localhost:5432/iceberg_catalog` and warehouse `s3://analytics-warehouse` (MinIO at `http://localhost:9000`).
- Creates/ensures the Iceberg table `airline_catalog.playground.flight_tickets` with `format-version=2` and `write.update.mode=copy-on-write`.
- Inserts a sample record and performs a Spark Iceberg MERGE (copy-on-write upsert) before reading the rows back via Spark.

## Conventions
- Schema/data models keep all composing classes together in a single module (e.g., `domain/flight_ticket.py`). Services, repositories, and adapters are one class per module.
- Favor self-explanatory names; if a comment feels necessary to clarify a name, the name should be improved instead. Avoid `ensure`/`bootstrap` in favor of straightforward verbs like `create`, `load`, or `get`.
- Keep index/magic details inside helpers instead of leaking positional logic to callers.
- Prefer immutable value objects (e.g., frozen dataclasses or frozen `BaseModel`s) and avoid multi-return signatures—create a value type instead when multiple outputs are needed.
