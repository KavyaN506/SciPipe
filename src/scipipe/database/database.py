
import os
from collections.abc import Generator
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker


def get_database_url() -> str:
    """Read the database URL from the environment."""

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError(
            "DATABASE_URL environment variable is not configured"
        )

    return database_url


def create_database_engine(
    database_url: str | None = None,
) -> Engine:
    """Create a SQLAlchemy engine."""

    resolved_url = database_url or get_database_url()

    return create_engine(
        resolved_url,
        pool_pre_ping=True,
    )

def run_database_migrations(engine: Engine) -> None:
    """Apply pending Alembic migrations to the database."""

    project_root = Path.cwd()
    alembic_ini = project_root / "alembic.ini"

    if not alembic_ini.is_file():
        package_root = Path(__file__).resolve().parents[3]
        alembic_ini = package_root / "alembic.ini"

    if not alembic_ini.is_file():
        raise FileNotFoundError(
            f"Alembic configuration not found. Checked: "
            f"{project_root / 'alembic.ini'} and "
            f"{package_root / 'alembic.ini'}"
        )

    config = Config(str(alembic_ini))

    with engine.begin() as connection:
        config.attributes["connection"] = connection
        command.upgrade(config, "head")


def create_session_factory(
    engine: Engine,
) -> sessionmaker[Session]:
    """Create a reusable SQLAlchemy session factory."""

    return sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )


def get_session(
    factory: sessionmaker[Session],
) -> Generator[Session, None, None]:
    """Provide a database session with automatic cleanup."""

    session = factory()

    try:
        yield session
    finally:
        session.close()
