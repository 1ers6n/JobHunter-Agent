from pathlib import Path

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


def create_sqlite_engine(database: str | Path) -> Engine:
    path = Path(database)
    path.parent.mkdir(parents=True, exist_ok=True)
    return create_engine(f"sqlite:///{path.as_posix()}", future=True)


def create_tables(engine: Engine) -> None:
    Base.metadata.create_all(engine)
