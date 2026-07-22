import pytest
from fastapi.testclient import TestClient


# ══════════════════════════════════════════════════════════════════════════════
# SYSTEM TESTS
# Fast — verify service infrastructure is healthy, no LLM calls
# ══════════════════════════════════════════════════════════════════════════════

class TestSystemEndpoints:

    def test_health_returns_200(self, client: TestClient):
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_response_has_required_fields(self, client: TestClient):
        data = client.get("/health").json()
        assert "status"  in data
        assert "app"     in data
        assert "version" in data
        assert "model"   in data

    def test_health_status_value_is_ok(self, client: TestClient):
        assert client.get("/health").json()["status"] == "ok"

    def test_docs_page_is_accessible(self, client: TestClient):
        response = client.get("/docs")
        assert response.status_code == 200


# ══════════════════════════════════════════════════════════════════════════════
# VALIDATION TESTS
# Fast — Pydantic rejects bad input before the pipeline ever runs
# ══════════════════════════════════════════════════════════════════════════════

class TestInputValidation:

    def test_code_too_short_returns_422(self, client: TestClient):
        """Pydantic enforces min_length=10 on the code field."""
        response = client.post("/review", json={"code": "x", "language": "python"})
        assert response.status_code == 422

    def test_missing_code_field_returns_422(self, client: TestClient):
        """code is a required field — omitting it must be rejected."""
        response = client.post("/review", json={"language": "python"})
        assert response.status_code == 422

    def test_unsupported_language_returns_422(self, client: TestClient):
        """SupportedLanguage enum rejects anything not in the allowed list."""
        response = client.post("/review", json={
            "code": "def hello(): return 42",
            "language": "cobol"
        })
        assert response.status_code == 422

    def test_empty_payload_returns_422(self, client: TestClient):
        """Completely empty body must be rejected."""
        response = client.post("/review", json={})
        assert response.status_code == 422

    def test_validation_error_body_contains_detail(self, client: TestClient):
        """FastAPI validation errors always include a detail field."""
        response = client.post("/review", json={"code": "x"})
        assert "detail" in response.json()


# ══════════════════════════════════════════════════════════════════════════════
# INTEGRATION TESTS
# Slow — two real Groq API calls total (one Python, one JavaScript)
# All assertions read from the shared session fixtures in conftest.py
# Run with:  pytest -m slow
# Skip with: pytest -m "not slow"
# ══════════════════════════════════════════════════════════════════════════════

@pytest.mark.slow
class TestReviewEndpointPython:
    """
    All tests here share a single Python review API call (python_review fixture).
    Adding a new assertion costs zero extra API calls.
    """

    # ── Top level shape ────────────────────────────────────────────────────────

    def test_response_has_all_top_level_fields(self, python_review: dict):
        assert "language"    in python_review
        assert "analysis"    in python_review
        assert "issues"      in python_review
        assert "improvement" in python_review
        assert "status"      in python_review

    def test_status_is_success(self, python_review: dict):
        assert python_review["status"] == "success"

    def test_language_reflected_correctly(self, python_review: dict):
        assert python_review["language"] == "python"

    # ── Analysis ───────────────────────────────────────────────────────────────

    def test_analysis_has_required_fields(self, python_review: dict):
        analysis = python_review["analysis"]
        assert "summary"       in analysis
        assert "quality_score" in analysis
        assert "complexity"    in analysis

    def test_quality_score_is_within_valid_range(self, python_review: dict):
        score = python_review["analysis"]["quality_score"]
        assert 1 <= score <= 10

    def test_complexity_is_valid_value(self, python_review: dict):
        complexity = python_review["analysis"]["complexity"]
        assert complexity in ["Low", "Medium", "High"]

    def test_summary_is_non_empty_string(self, python_review: dict):
        summary = python_review["analysis"]["summary"]
        assert isinstance(summary, str)
        assert len(summary) > 0

    # ── Issues ─────────────────────────────────────────────────────────────────

    def test_issues_has_required_fields(self, python_review: dict):
        issues = python_review["issues"]
        assert "issues"       in issues
        assert "total_issues" in issues

    def test_issues_list_is_a_list(self, python_review: dict):
        assert isinstance(python_review["issues"]["issues"], list)

    def test_total_issues_matches_list_length(self, python_review: dict):
        """total_issues must always equal len(issues) — the improver relies on this."""
        issues = python_review["issues"]
        assert issues["total_issues"] == len(issues["issues"])

    # ── Improvement ────────────────────────────────────────────────────────────

    def test_improvement_has_required_fields(self, python_review: dict):
        improvement = python_review["improvement"]
        assert "improved_code" in improvement
        assert "changes_made"  in improvement

    def test_improved_code_is_non_empty_string(self, python_review: dict):
        improved_code = python_review["improvement"]["improved_code"]
        assert isinstance(improved_code, str)
        assert len(improved_code) > 0

    def test_changes_made_is_a_list(self, python_review: dict):
        assert isinstance(python_review["improvement"]["changes_made"], list)


@pytest.mark.slow
class TestReviewEndpointJavaScript:
    """
    Verifies the pipeline works for a second language.
    Shares one JavaScript API call via the javascript_review fixture.
    """

    def test_javascript_review_returns_correct_language(self, javascript_review: dict):
        assert javascript_review["language"] == "javascript"

    def test_javascript_review_has_issues(self, javascript_review: dict):
        """SQL injection in the JS code should be caught."""
        issues = javascript_review["issues"]
        assert isinstance(issues["issues"], list)

    def test_javascript_status_is_success(self, javascript_review: dict):
        assert javascript_review["status"] == "success"