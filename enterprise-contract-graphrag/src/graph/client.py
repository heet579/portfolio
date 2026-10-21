from neo4j import Driver, GraphDatabase

from src.core.config import Settings


def create_driver(settings: Settings) -> Driver:
    return GraphDatabase.driver(
        settings.neo4j_uri, auth=(settings.neo4j_user, settings.neo4j_password.get_secret_value())
    )


def health(driver: Driver) -> bool:
    try:
        driver.verify_connectivity()
        return True
    except Exception:
        return False
