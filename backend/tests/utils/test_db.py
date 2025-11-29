from collections.abc import Generator
from sqlmodel import Session

from app.core.db import create_test_engine


engine = create_test_engine()


def get_test_db() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
