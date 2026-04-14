"""Shared test fixtures."""

from __future__ import annotations

import pytest
import httpx
import respx

from n8n_mcp.config import Settings
from n8n_mcp.client import N8NClient


@pytest.fixture
def test_settings():
    """Settings with write_mode enabled for testing."""
    return Settings(
        _env_file=None,
        base_url="http://n8n-test:5678",
        api_key="test-api-key",
        write_mode=True,
        timeout=5,
        max_items=50,
    )


@pytest.fixture
def readonly_settings():
    """Settings with write_mode disabled."""
    return Settings(
        _env_file=None,
        base_url="http://n8n-test:5678",
        api_key="test-api-key",
        write_mode=False,
        timeout=5,
        max_items=50,
    )


@pytest.fixture
def mock_client(test_settings, respx_mock):
    """N8NClient with mocked httpx transport and write_mode=True."""
    client = N8NClient(test_settings)
    return client


@pytest.fixture
def readonly_client(readonly_settings, respx_mock):
    """N8NClient with mocked httpx transport and write_mode=False."""
    client = N8NClient(readonly_settings)
    return client


# -- Sample response data --------------------------------------------------

SAMPLE_WORKFLOW = {
    "id": "wf-1",
    "name": "Test Workflow",
    "active": True,
    "nodes": [{"type": "n8n-nodes-base.start", "name": "Start"}],
    "connections": {},
    "createdAt": "2026-01-01T00:00:00.000Z",
    "updatedAt": "2026-04-01T00:00:00.000Z",
    "tags": [{"id": "tag-1", "name": "production"}],
}

SAMPLE_EXECUTION = {
    "id": "exec-1",
    "workflowId": "wf-1",
    "status": "success",
    "startedAt": "2026-04-01T12:00:00.000Z",
    "stoppedAt": "2026-04-01T12:00:05.000Z",
    "data": {"resultData": {"runData": {}}},
}

SAMPLE_TAG = {"id": "tag-1", "name": "production", "createdAt": "2026-01-01T00:00:00.000Z"}

SAMPLE_CREDENTIAL = {
    "id": "cred-1",
    "name": "My Slack",
    "type": "slackApi",
    "createdAt": "2026-01-01T00:00:00.000Z",
}

SAMPLE_VARIABLE = {"id": "var-1", "key": "API_URL", "value": "https://api.example.com"}

SAMPLE_DATA_TABLE = {
    "id": "dt-1",
    "name": "customers",
    "columns": [
        {"name": "email", "type": "string"},
        {"name": "status", "type": "string"},
    ],
}

SAMPLE_AUDIT = {
    "Credentials Risk Report": {"risk": "credentials", "sections": []},
    "Instance Risk Report": {"risk": "instance", "sections": []},
}
