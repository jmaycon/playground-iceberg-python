Playground that wires PyIceberg to the MinIO + Postgres catalog from `docker-compose.yml`, targeting Iceberg format version 2 with a Java-style Pydantic data model and Spring Boot-like configuration properties (Dynaconf + ApplicationConfig wiring). PyArrow handles I/O; PyIceberg creates/reads the table.

## Run It
- Start the backing services: `docker compose up -d`
- Install deps with uv (Python 3.12+): `uv sync`
- Execute via module entrypoint: `PYTHONPATH=src uv run python -m playground_iceberg_python`

## Configuration
- Settings live in `resources/application.yml` under `iceberg`, `s3`, and `trino` keys and are loaded via Dynaconf (https://github.com/dynaconf/dynaconf). Values are bound explicitly (no `**kwargs`/fallbacks) inside `ApplicationConfig`.
- Avro schema sits under `resources/schemas/avro/FlightTicket.schema.avsc`.
- Sample payloads come from `FlightTicketSample` (deterministic `sample()` or Faker-backed `random_sample()`).
- Validators using `@model_validator(mode="after")` follow the `_post_construct` naming convention.

## What It Does
- Connects to the JDBC catalog at `postgresql://iceberg:iceberg@localhost:5432/iceberg` and warehouse `s3://iceberg/warehouse` (MinIO at `http://localhost:9000`).
- Builds the FlightTicket schema into an Iceberg table `playground.flight_tickets` with `format-version=2` (PyIceberg currently cannot write v3).
- Inserts a sample record via PyArrow/PyIceberg and reads it back through PyIceberg scans.

## Conventions
- Schema/data models keep all composing classes together in a single module (e.g., `domain/flight_ticket.py`). Services, repositories, and adapters are one class per module.
- Favor self-explanatory names; if a comment feels necessary to clarify a name, the name should be improved instead. Avoid `ensure`/`bootstrap` in favor of straightforward verbs like `create`, `load`, or `get`.
- Keep index/magic details inside helpers instead of leaking positional logic to callers.
- Prefer immutable value objects (e.g., frozen dataclasses or frozen `BaseModel`s) and avoid multi-return signatures—create a value type instead when multiple outputs are needed.
