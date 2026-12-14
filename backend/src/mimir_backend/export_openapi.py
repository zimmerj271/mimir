"""Write the registered FastAPI OpenAPI document to stdout without starting the app."""

import json

from fastapi import FastAPI
from sqlalchemy import URL

from mimir_backend.auth_http import create_app


def offline_app() -> FastAPI:
    """Use inert configuration for offline schema generation and ASGI tests."""
    return create_app(
        auth_url=URL.create("postgresql+psycopg", username="mimir_auth"),
        api_url=URL.create("postgresql+psycopg", username="mimir_api"),
        cli_authority="127.0.0.1:8000",
        default_model_config_id="schema-export",
        enabled_model_config_ids=frozenset({"schema-export"}),
    )


def main() -> None:
    print(json.dumps(offline_app().openapi(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
