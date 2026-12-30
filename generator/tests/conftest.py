import pytest

from saltmere.archive import build


@pytest.fixture(scope="session")
def db():
    return build()
