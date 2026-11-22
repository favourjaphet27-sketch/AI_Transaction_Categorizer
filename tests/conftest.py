import os
import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine, delete
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from models import Base, TransactionSuggestion

load_dotenv()
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")


@pytest.fixture(scope="session")
def engine():
    if not TEST_DATABASE_URL:
        raise RuntimeError("TEST_DATABASE_URL is not set")
    # Safety guard: refuse to run against anything that isn't clearly a test database
    if "test" not in make_url(TEST_DATABASE_URL).database:
        raise RuntimeError(
            "TEST_DATABASE_URL must point to a database with 'test' in its name"
        )

    eng = create_engine(TEST_DATABASE_URL)
    Base.metadata.drop_all(eng)
    Base.metadata.create_all(eng)
    yield eng
    eng.dispose()


@pytest.fixture
def db(engine):
    with Session(engine) as session:
        yield session
        session.rollback()
        session.execute(delete(TransactionSuggestion))
        session.commit()
