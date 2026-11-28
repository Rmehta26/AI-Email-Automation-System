"""Tests for backend/database.py (SQLite only; no API keys or network needed).

Run from the project root:  python -m pytest -q tests/test_database.py
"""

import importlib

import pytest


@pytest.fixture
def db(tmp_path, monkeypatch):
    import backend.database as database

    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "test.db"))
    database.init_db()
    return database


def _new_email(db, **overrides):
    record = {"sender": "a@example.com", "subject": "Hello", "body": "Body", "status": "Drafted", "reply": "Draft"}
    record.update(overrides)
    return db.insert_email(record)


def test_reply_only_update_keeps_the_status(db):
    email_id = _new_email(db)
    assert db.update_email_status(email_id, reply="Edited reply") is True
    email = db.get_email_by_id(email_id)
    assert email["status"] == "Drafted"  # was overwritten with NULL before the fix
    assert email["reply"] == "Edited reply"


def test_patch_call_with_status_none_keeps_the_status(db):
    """Exactly what PATCH /emails/{id} does with a reply-only body: update_email_status(id, None, reply)."""
    email_id = _new_email(db)
    assert db.update_email_status(email_id, None, "Edited reply") is True
    assert db.get_email_by_id(email_id)["status"] == "Drafted"


def test_status_only_update_keeps_the_reply(db):
    email_id = _new_email(db)
    assert db.update_email_status(email_id, status="Sent") is True
    email = db.get_email_by_id(email_id)
    assert (email["status"], email["reply"]) == ("Sent", "Draft")


def test_status_and_reply_update(db):
    email_id = _new_email(db)
    assert db.update_email_status(email_id, "Sent", "Final reply") is True
    email = db.get_email_by_id(email_id)
    assert (email["status"], email["reply"]) == ("Sent", "Final reply")


def test_empty_update_and_missing_email(db):
    email_id = _new_email(db)
    assert db.update_email_status(email_id) is True  # nothing to change, email exists
    assert db.update_email_status(9999, status="Sent") is False
    assert db.update_email_status(9999) is False


def test_module_still_imports_cleanly():
    importlib.reload(importlib.import_module("backend.database"))
