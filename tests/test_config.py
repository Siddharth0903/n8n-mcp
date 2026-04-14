"""Tests for configuration management."""

from n8n_mcp.config import Settings


def test_defaults():
    s = Settings(api_key="k")
    assert s.base_url == "http://localhost:5678"
    assert s.write_mode is False
    assert s.timeout == 30
    assert s.max_items == 100


def test_custom_values():
    s = Settings(
        base_url="http://custom:1234",
        api_key="my-key",
        write_mode=True,
        timeout=60,
        max_items=200,
    )
    assert s.base_url == "http://custom:1234"
    assert s.api_key == "my-key"
    assert s.write_mode is True
    assert s.timeout == 60
    assert s.max_items == 200


def test_webhook_defaults():
    s = Settings(api_key="k")
    assert s.webhook_username == ""
    assert s.webhook_password == ""
