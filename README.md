Playground that wires PyIceberg to the MinIO + Postgres catalog from `docker-compose.yml`, targeting Iceberg format version 3 with a Java-style Pydantic data model and Spring Boot-like configuration properties (Dynaconf + ApplicationConfig wiring).

## Run It
- Start the backing services: `docker compose up -d`
- Install deps with uv (Python 3.12+): `uv sync`
- Execute via module entrypoint: `uv run python -m playground_iceberg_python`

## Configuration
- Settings live in `resources/application.yml` and are loaded via Dynaconf (https://github.com/dynaconf/dynaconf) with env prefix `PLAYGROUND_...`. Beans are wired via `ApplicationConfig` for a Spring-like feel.
- Avro schema sits under `resources/schemas/avro/FlightTicket.schema.avsc`.
- Sample payload is produced in-memory from `FlightTicketSample` (deterministic or Faker-backed).
- Random sample generation is available via Faker (`FlightTicketSample.random_sample()`); deterministic example is `FlightTicketSample.sample()`.
- Validators using `@model_validator(mode="after")` follow the `_post_construct` naming convention.

## What It Does
- Connects to the JDBC catalog at `postgresql://iceberg:iceberg@localhost:5432/iceberg` and warehouse `s3://iceberg/warehouse` (MinIO at `http://localhost:9000`)
- Builds the FlightTicket schema into an Iceberg table `playground.flight_tickets` with `format-version=3`
- Validates a sample record via Pydantic (deterministic or Faker-backed sample)

## Conventions
- Schema/data models keep all composing classes together in a single module (e.g., `domain/flight_ticket.py`).
- Services, repositories, and adapters are one class per module with explicit names (avoid abbreviations like `kwargs`).
- Favor self-explanatory names; if a comment feels necessary to clarify a name, the name should be improved instead.
- Prefer conventional verbs (create/load/get) over `ensure`/`bootstrap`; name methods after what they do (e.g., `create_or_load_table`, `initialize_sample_data`).
- Keep index/magic details hidden inside helpers (e.g., table name handling lives in `IcebergIdentifiers`).
