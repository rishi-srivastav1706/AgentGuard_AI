from sqlalchemy.exc import SQLAlchemyError

from app.db import session as db_session
from app import main


def test_root_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "Welcome to AgentGuard AI"
    assert response.json()["version"] == "0.1.0"
    assert response.json()["status"] == "running"


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "agentguard-backend",
    }


def test_readiness_endpoint_when_database_connected(client, monkeypatch):
    class FakeConnection:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def execute(self, statement):
            assert str(statement) == "SELECT 1"

    monkeypatch.setattr(
        main.engine,
        "connect",
        lambda: FakeConnection(),
    )

    response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "database": "connected",
    }


def test_readiness_endpoint_when_database_disconnected(client, monkeypatch):
    def failed_connection():
        raise SQLAlchemyError("Simulated database connection failure")

    monkeypatch.setattr(
        main.engine,
        "connect",
        failed_connection,
    )

    response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "not_ready",
        "database": "disconnected",
    }


def test_get_db_closes_session(monkeypatch):
    class FakeSession:
        closed = False

        def close(self):
            self.closed = True

    fake_session = FakeSession()

    monkeypatch.setattr(
        db_session,
        "SessionLocal",
        lambda: fake_session,
    )

    generator = db_session.get_db()

    yielded_session = next(generator)

    assert yielded_session is fake_session
    assert fake_session.closed is False

    generator.close()

    assert fake_session.closed is True
