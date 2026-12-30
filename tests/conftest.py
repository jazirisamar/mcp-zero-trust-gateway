import pytest

TEST_SECRET = "test-secret-with-at-least-32-characters!!"


@pytest.fixture(autouse=True)
def jwt_secret(monkeypatch):
    monkeypatch.setenv("GATEWAY_JWT_SECRET", TEST_SECRET)