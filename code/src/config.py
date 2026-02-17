from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import os

try:
    from dotenv import load_dotenv
except Exception:  # pragma: no cover
    load_dotenv = None

if load_dotenv is not None:
    load_dotenv()


@dataclass(frozen=True)
class Settings:
    storage_backend: str
    postgres_url: str
    auto_create_tables: bool


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    backend = os.getenv("STORAGE_BACKEND", "inmemory").strip().lower()
    postgres_url = os.getenv(
        "POSTGRES_URL",
        "postgresql+psycopg2://postgres:postgres@localhost:5432/support_ai",
    )
    auto_create = os.getenv("AUTO_CREATE_TABLES", "true").strip().lower() in {"1", "true", "yes"}

    if backend not in {"inmemory", "postgres"}:
        backend = "inmemory"

    return Settings(
        storage_backend=backend,
        postgres_url=postgres_url,
        auto_create_tables=auto_create,
    )
