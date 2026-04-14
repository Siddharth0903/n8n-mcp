"""Tests for admin tools."""

from __future__ import annotations

import json

import httpx
import pytest
import respx

from n8n_mcp.tools import admin
from tests.conftest import SAMPLE_AUDIT


@pytest.mark.asyncio
async def test_generate_audit(mock_client):
    respx.post("http://n8n-test:5678/api/v1/audit").mock(
        return_value=httpx.Response(200, json=SAMPLE_AUDIT)
    )
    result = json.loads(await admin.generate_audit(mock_client))
    assert "Credentials Risk Report" in result


@pytest.mark.asyncio
async def test_generate_audit_with_categories(mock_client):
    respx.post("http://n8n-test:5678/api/v1/audit").mock(
        return_value=httpx.Response(200, json=SAMPLE_AUDIT)
    )
    await admin.generate_audit(mock_client, categories=["credentials", "nodes"])
    body = json.loads(respx.calls[0].request.content)
    assert "credentials" in body["additionalOptions"]["categories"]


@pytest.mark.asyncio
async def test_discover_capabilities(mock_client):
    discover_resp = {
        "data": {
            "scopes": ["workflow:read", "workflow:write"],
            "resources": {"workflow": {"operations": ["read", "create"]}},
        }
    }
    respx.get("http://n8n-test:5678/api/v1/discover").mock(
        return_value=httpx.Response(200, json=discover_resp)
    )
    result = json.loads(await admin.discover_capabilities(mock_client))
    assert "workflow:read" in result["data"]["scopes"]


@pytest.mark.asyncio
async def test_source_control_pull_requires_write(readonly_client):
    result = json.loads(await admin.source_control_pull(readonly_client))
    assert "disabled" in result["error"]


@pytest.mark.asyncio
async def test_source_control_pull(mock_client):
    respx.post("http://n8n-test:5678/api/v1/source-control/pull").mock(
        return_value=httpx.Response(200, json={"status": "ok", "imported": 2})
    )
    result = json.loads(await admin.source_control_pull(mock_client))
    assert result["imported"] == 2
