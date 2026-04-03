from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base

from app.config import get_settings

Base = declarative_base()


def database_url() -> str:
    return f"sqlite:///{get_settings().db_path}"


@lru_cache(maxsize=1)
def engine():
    return create_engine(database_url(), future=True)


@contextmanager
def session() -> Iterator[Session]:
    db_session = Session(engine())
    try:
        yield db_session
    finally:
        db_session.close()


def reset_engine() -> None:
    engine().dispose()
    engine.cache_clear()


def initialize_database() -> None:
    Base.metadata.create_all(bind=engine())