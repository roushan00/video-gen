"""Sync SQLAlchemy engine/session — shared by API routes and Celery workers.

Decision (docs/design/001): workers are sync Celery; using one sync session
layer everywhere beats maintaining parallel async/sync stacks.
"""
from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True, pool_size=10)
SessionFactory = sessionmaker(engine, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    """FastAPI dependency."""
    with SessionFactory() as session:
        yield session


@contextmanager
def db_session() -> Iterator[Session]:
    """Worker-side session with commit/rollback semantics."""
    session = SessionFactory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
