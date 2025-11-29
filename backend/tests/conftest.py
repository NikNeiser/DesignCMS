from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, text, SQLModel

from app.core.config import settings
from app.core.db import init_db
from app.main import app
from app.api.deps import get_db
from tests.utils.user import authentication_token_from_email
from tests.utils.utils import get_superuser_token_headers
from .utils.test_db import engine, get_test_db

app.dependency_overrides[get_db] = get_test_db


@pytest.fixture(scope="session", autouse=True)
def db() -> Generator[Session, None, None]:

    SQLModel.metadata.create_all(bind=engine)

    with Session(engine) as session:
        init_db(session)
        yield session

    # TRUNCATE всех таблиц после каждого теста
    tables = SQLModel.metadata.tables.keys()
    for table in tables:
        session.exec(text(f'TRUNCATE TABLE "{table}" CASCADE;'))
    session.commit()


@pytest.fixture(scope="module")
def client() -> Generator[TestClient, None, None]:
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="module")
def superuser_token_headers(client: TestClient) -> dict[str, str]:
    return get_superuser_token_headers(client)


@pytest.fixture(scope="module")
def normal_user_token_headers(client: TestClient, db: Session) -> dict[str, str]:
    return authentication_token_from_email(
        client=client, email=settings.EMAIL_TEST_USER, db=db
    )
