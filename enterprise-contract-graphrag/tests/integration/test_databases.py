import os

import pytest
from sqlalchemy import text

from src.core.config import get_settings
from src.database.session import engine
from src.graph.client import create_driver

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_INTEGRATION_TESTS") != "1",
    reason="start Docker services and set RUN_INTEGRATION_TESTS=1",
)


def test_pgvector_extension() -> None:
    with engine.connect() as connection:
        assert (
            connection.execute(
                text("SELECT extname FROM pg_extension WHERE extname='vector'")
            ).scalar_one()
            == "vector"
        )


def test_neo4j_connectivity() -> None:
    driver = create_driver(get_settings())
    try:
        driver.verify_connectivity()
    finally:
        driver.close()
