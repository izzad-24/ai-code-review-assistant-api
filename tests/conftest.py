import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture(scope="session")
def client():
    """
    A single TestClient shared across every test in the session.
    Compiled once, reused for all tests — no pipeline rebuild overhead.
    """
    with TestClient(app) as c:
        c.timeout = 120.0
        yield c


@pytest.fixture(scope="session")
def python_review(client: TestClient):
    """
    Makes ONE real API call with Python code.
    Every integration test that needs a Python review reads from this.
    Prevents redundant Groq calls and avoids rate limits.
    """
    response = client.post("/review", json={
        "code": """
def divide(a, b):
    result = a / b
    password = "admin123"
    return result
""",
        "language": "python",
    })
    assert response.status_code == 200, (
        f"Pipeline failed during fixture setup: {response.json()}"
    )
    return response.json()


@pytest.fixture(scope="session")
def javascript_review(client: TestClient):
    """
    Makes ONE real API call with JavaScript code.
    Reused across all JavaScript-specific integration tests.
    """
    response = client.post("/review", json={
        "code": """
function fetchUser(id) {
    const query = "SELECT * FROM users WHERE id = " + id;
    return db.execute(query);
}
""",
        "language": "javascript",
    })
    assert response.status_code == 200, (
        f"Pipeline failed during fixture setup: {response.json()}"
    )
    return response.json()