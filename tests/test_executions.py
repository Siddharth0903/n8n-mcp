"""Tests for execution tools."""

from __future__ import annotations

import json

import httpx
import pytest
import respx

from n8n_mcp.tools import executions
from tests.conftest import SAMPLE_EXECUTION


@pytest.mark.asyncio
async def test_list_executions(mock_client):
    respx.get("http://n8n-test:5678/api/v1/executions").mock(
        return_value=httpx.Response(200, json={"data": [SAMPLE_EXECUTION], "nextCursor": None})
    )
    result = json.loads(await executions.list_executions(mock_client))
    assert len(result) == 1
    assert result[0]["status"] == "success"


@pytest.mark.asyncio
async def test_list_executions_with_status_filter(mock_client):
    respx.get("http://n8n-test:5678/api/v1/executions").mock(
        return_value=httpx.Response(200, json={"data": [], "nextCursor": None})
    )
    await executions.list_executions(mock_client, status="error")
    assert "status=error" in str(respx.calls[0].request.url)


@pytest.mark.asyncio
async def test_get_execution(mock_client):
    respx.get("http://n8n-test:5678/api/v1/executions/exec-1").mock(
        return_value=httpx.Response(200, json=SAMPLE_EXECUTION)
    )
    result = json.loads(await executions.get_execution(mock_client, "exec-1"))
    assert result["id"] == "exec-1"


@pytest.mark.asyncio
async def test_retry_execution(mock_client):
    respx.post("http://n8n-test:5678/api/v1/executions/exec-1/retry").mock(
        return_value=httpx.Response(200, json=SAMPLE_EXECUTION)
    )
    result = json.loads(await executions.retry_execution(mock_client, "exec-1"))
    assert result["id"] == "exec-1"


@pytest.mark.asyncio
async def test_retry_execution_requires_write(readonly_client):
    result = json.loads(await executions.retry_execution(readonly_client, "exec-1"))
    assert "disabled" in result["error"]


@pytest.mark.asyncio
async def test_stop_execution(mock_client):
    respx.post("http://n8n-test:5678/api/v1/executions/exec-1/stop").mock(
        return_value=httpx.Response(200, json=SAMPLE_EXECUTION)
    )
    result = json.loads(await executions.stop_execution(mock_client, "exec-1"))
    assert result["id"] == "exec-1"


@pytest.mark.asyncio
async def test_stop_many_executions(mock_client):
    respx.post("http://n8n-test:5678/api/v1/executions/stop").mock(
        return_value=httpx.Response(200, json={"stopped": 3})
    )
    result = json.loads(await executions.stop_many_executions(
        mock_client, ["running", "waiting"]
    ))
    assert result["stopped"] == 3


@pytest.mark.asyncio
async def test_get_execution_tags(mock_client):
    respx.get("http://n8n-test:5678/api/v1/executions/exec-1/tags").mock(
        return_value=httpx.Response(200, json=[{"id": "tag-1", "name": "reviewed"}])
    )
    result = json.loads(await executions.get_execution_tags(mock_client, "exec-1"))
    assert result[0]["name"] == "reviewed"


@pytest.mark.asyncio
async def test_update_execution_tags_requires_write(readonly_client):
    result = json.loads(await executions.update_execution_tags(
        readonly_client, "exec-1", ["tag-1"]
    ))
    assert "disabled" in result["error"]
