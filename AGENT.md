# Project Layout Agent (reference)

Use this file as an example for keeping uv-based Python projects in a Java-ish layout with clear resource separation.

## Recommended Structure
```
ProjectName/
  pyproject.toml
  uv.lock
  README.md
  .gitignore
  .python-version
  .env.example

  src/
    project_name/
      __init__.py
      __main__.py
      config/
        __init__.py
        application_config.py
        dynaconf_settings_loader.py
        iceberg_properties.py
        s3_config.py
        trino_config.py
      logging.py
      domain/
        __init__.py
        flight_ticket.py        # data model + composing types in one module
        flight_ticket_sample.py # sample/random generators
      application/
        __init__.py
        flight_ticket_service.py
      infrastructure/
        __init__.py
        flight_ticket_repository.py
        flight_ticket_schema.py
        spark_iceberg_writer.py
        spark_session_factory.py
        trino_client.py

  resources/
    templates/
    sql/
    schemas/
      avro/

  tests/
    __init__.py
    unit/
      test_*.py
    integration/
      test_*.py
    resources/
      fixtures/

  scripts/
    run_local.sh

  docker/
    Dockerfile
    compose.yaml
```

## Notes
- Keep application settings in `resources/application.(yaml|yml|properties)` and load via Dynaconf for Spring Boot-like ergonomics.
- Place shared schemas under `resources/schemas` (e.g., Avro, JSON).
- Prefer `python -m project_name` for entrypoints to mirror Java-style main classes.
- Naming should stay readable (Coleman–Liau friendly): explicit, concise, avoid abbreviations like `kwargs`.
- Schema/data models keep all composing types in a single module; services/repositories/adapters stay one class per module.
- If a comment feels necessary just to explain a name, improve the name instead.
- Avoid `from __future__ import annotations` unless explicitly required; rely on standard typing behavior for clarity.
- Apply YAGNI: do not add defensive helpers or checks unless they are used (e.g., avoid unused resource guards).
- Use conventional verbs: `create/load/get` instead of `ensure`/`bootstrap`; name methods after the pattern they implement.
- Keep index/magic details inside helpers (e.g., table name extraction handled inside utils) instead of leaking `[-1]` to callers.
- Keep control flow straightforward; avoid single-line `if/else` (ternary) expressions—prefer explicit multi-line blocks.
- Helper names should be actions (e.g., `build_table_name_parts`) rather than nouny placeholders.
- Avoid noun-like getters unless they expose a stored property; computed helpers should use action verbs (e.g., `normalize_identifier`, `extract_table_name`).
- Static utility methods must include a brief docstring with a one-line summary and a single example of usage.
- If a dependency can be initialized in a constructor, do it there (avoid lazy singletons unless required by design).
- Each infrastructure module should define a `*Module` factory class and initialize all dependencies in its constructor to fail fast.
- Any configuration that varies by environment (local/dev/prod) must live in `resources/application.*`; only constants may be hardcoded in code.
- Use only required annotations/decorators and model config options; avoid unnecessary `@classmethod`/`@staticmethod`/`extra=...` unless the design truly needs them.
- `@model_validator(mode="after")` methods should be named `_post_construct` for consistency.
- Do not hardcode configuration defaults in Python classes; rely on Dynaconf-loaded values from `resources/application.*`.
- Map Dynaconf settings explicitly into config objects (avoid implicit wildcard validation that drags extra keys or `dict.get` fallbacks).
- When binding config objects, pass properties explicitly rather than splatting dicts (e.g., avoid `**settings`; set each field by name).
- Pre-compute derived config structures (like catalog parameters) during construction instead of building them on-demand and store them immutably.
- Prefer value objects over tuples for identifiers (wrap in a class with `to_tuple()` instead of returning raw tuples to callers).
- Prefer immutable value objects where possible (e.g., `@dataclass(frozen=True)`), and freeze `BaseModel` configs when practical.
- BaseModel classes should be frozen/immutable when possible (e.g., `model_config = ConfigDict(frozen=True)`).
- Avoid using `object.__setattr__` or `PrivateAttr` tricks to mutate frozen models; prefer validator-driven `model_copy(update=...)` or plain fields.
- Do not set `model_config = ConfigDict(arbitrary_types_allowed=True)`; prefer supported/validated types or plain classes instead of opting out.
- Avoid multiple return values; if more than one value is needed, wrap them in a dedicated data type/value object. Keep control flow single-exit where practical—avoid multiple `return` statements within a function/method.
- Annotate all methods/functions with explicit types (except `self`); never use `object` as a placeholder type.
- Use Conventional Commits for git history (e.g., `feat: ...`, `fix: ...`, `chore: ...`).
- Open new work on a dedicated branch; only rebase/merge when explicitly requested.
