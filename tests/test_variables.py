"""Tests for variable tools."""

from __future__ import annotations

import json

import httpx
import pytest
import respx

from n8n_mcp.tools import variables
from tests.conftest import SAMPLE_VARIABLE


@pytest.mark.asyncio
async def test_list_variables(mock_client):
    respx.get("http://n8n-test:5678/api/v1/variables").mock(
        return_value=httpx.Response(200, json={"data": [SAMPLE_VARIABLE], "nextCursor": None})
    )
    result = json.loads(await variables.list_variables(mock_client))
    assert len(result) == 1
    assert result[0]["key"] == "API_URL"


@pytest.mark.asyncio
async def test_create_variable_requires_write(readonly_client):
    result = json.loads(await variables.create_variable(readonly_client, "KEY", "value"))
    assert "disabled" in result["error"]


@pytest.mark.asyncio
async def test_create_variable(mock_client):
    respx.post("http://n8n-test:5678/api/v1/variables").mock(
        return_value=httpx.Response(201, json={"status": "success"})
    )
    result = json.loads(await variables.create_variable(mock_client, "KEY", "value"))
    assert result["status"] == "success"


@pytest.mark.asyncio
async def test_update_variable(mock_client):
    respx.put("http://n8n-test:5678/api/v1/variables/var-1").mock(
        return_value=httpx.Response(204)
    )
    result = json.loads(await variables.update_variable(mock_client, "var-1", "KEY", "new-value"))
    assert result["status"] == "success"
