"""Fix 7 - CORS must use explicit origins, not a wildcard with credentials."""

from agent.backend.main import DEFAULT_ALLOWED_ORIGINS, app, get_allowed_origins


def test_defaults_to_local_dev_origins(monkeypatch):
    monkeypatch.delenv("ALLOWED_ORIGINS", raising=False)
    assert get_allowed_origins() == DEFAULT_ALLOWED_ORIGINS
    assert "http://localhost:3000" in get_allowed_origins()


def test_reads_comma_separated_origins_from_env(monkeypatch):
    monkeypatch.setenv(
        "ALLOWED_ORIGINS", "http://localhost:3000, https://app.example.com ,"
    )
    assert get_allowed_origins() == [
        "http://localhost:3000",
        "https://app.example.com",
    ]


def test_blank_env_falls_back_to_defaults(monkeypatch):
    monkeypatch.setenv("ALLOWED_ORIGINS", "   ")
    assert get_allowed_origins() == DEFAULT_ALLOWED_ORIGINS


def test_configured_middleware_is_not_a_wildcard():
    cors = [m for m in app.user_middleware if "CORSMiddleware" in str(m.cls)]
    assert cors, "CORS middleware should be registered"
    origins = cors[0].kwargs["allow_origins"]
    assert "*" not in origins
    assert cors[0].kwargs["allow_credentials"] is True
