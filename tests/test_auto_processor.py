"""Tests for backend/auto_processor.py: API timeouts and the reply fallback (no network, no API keys)."""

import importlib

import pytest


class _Resp:
    def __init__(self, status, payload):
        self.status_code = status
        self._payload = payload

    def json(self):
        return self._payload


@pytest.fixture
def processor(tmp_path, monkeypatch):
    import backend.database as database

    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "test.db"))
    database.init_db()
    import backend.auto_processor as ap

    monkeypatch.setattr(ap, "LEGACY_LOG_FILE", str(tmp_path / "automation_logs.json"))
    return ap, database


def _fake_post(calls, reply_status=200):
    def post(url, json=None, timeout=None):
        calls.append((url.rsplit("/", 1)[-1], timeout))
        if url.endswith("/predict"):
            return _Resp(200, {"is_spam": False, "confidence": 0.9})
        if url.endswith("/categorize"):
            return _Resp(200, {"category": "Work", "urgency": "High", "sentiment": "Neutral"})
        if url.endswith("/extract-actions"):
            return _Resp(200, {"action_items": ["Reply by Friday"]})
        return _Resp(reply_status, {"reply": "Sure, see you then."})

    return post


def test_timeout_default_and_env_override(monkeypatch):
    """Default 30 s (was a hard-coded 2 s); API_TIMEOUT_SECONDS overrides it. Assumes no .env sets it."""
    import backend.auto_processor as ap

    monkeypatch.delenv("API_TIMEOUT_SECONDS", raising=False)
    assert importlib.reload(ap).API_TIMEOUT_SECONDS == 30.0
    monkeypatch.setenv("API_TIMEOUT_SECONDS", "12")
    assert importlib.reload(ap).API_TIMEOUT_SECONDS == 12.0


def test_every_api_call_uses_the_configured_timeout(processor, monkeypatch):
    ap, database = processor
    calls = []
    monkeypatch.setattr(ap, "API_TIMEOUT_SECONDS", 30.0)
    monkeypatch.setattr(ap.requests, "post", _fake_post(calls))
    ap.process_email_item({"sender": "a@b.c", "subject": "Meeting", "body": "Can we meet Friday?"})
    assert [name for name, _ in calls] == ["predict", "categorize", "extract-actions", "reply"]
    assert all(timeout == 30.0 for _, timeout in calls)  # categorize/extract/reply used 2 s before
    saved = database.get_emails(limit=1)[0]
    assert (saved["category"], saved["reply"]) == ("Work", "Sure, see you then.")


def test_non_200_reply_gets_the_fallback_text(processor, monkeypatch):
    ap, database = processor
    monkeypatch.setattr(ap.requests, "post", _fake_post([], reply_status=500))
    ap.process_email_item({"sender": "a@b.c", "subject": "Hi", "body": "Hello there"})
    assert database.get_emails(limit=1)[0]["reply"].startswith("Thank you for your email")  # was "" before
