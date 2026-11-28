
import os
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from scipipe.database.models import Base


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


def create_session_factory(
    engine: Engine,
) -> sessionmaker[Session]:
    """Create a reusable SQLAlchemy session factory."""

    return sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )


def create_database_tables(engine: Engine) -> None:
    """Create all registered SciPipe database tables."""

    Base.metadata.create_all(engine)


def get_session(
    factory: sessionmaker[Session],
) -> Generator[Session, None, None]:
    """Provide a database session with automatic cleanup."""

    session = factory()

    try:
        yield session
    finally:
        session.close()
