"""Tests for the N8N API client."""

from __future__ import annotations

import json

import httpx
import pytest
import respx

from n8n_mcp.client import N8NClient, WRITE_DISABLED
from n8n_mcp.config import Settings


@pytest.fixture
def client(respx_mock):
    settings = Settings(
        base_url="http://n8n-test:5678",
        api_key="test-key",
        write_mode=True,
        timeout=5,
    )
    return N8NClient(settings)


@pytest.fixture
def readonly(respx_mock):
    settings = Settings(
        base_url="http://n8n-test:5678",
        api_key="test-key",
        write_mode=False,
    )
    return N8NClient(settings)


# -- Header injection -------------------------------------------------------

@pytest.mark.asyncio
async def test_api_key_header(client):
    respx.get("http://n8n-test:5678/api/v1/tags").mock(
        return_value=httpx.Response(200, json={"data": []})
    )
    await client.get("/tags")
    assert respx.calls[0].request.headers["X-N8N-API-KEY"] == "test-key"


# -- Error handling ----------------------------------------------------------

@pytest.mark.asyncio
async def test_404_returns_error(client):
    respx.get("http://n8n-test:5678/api/v1/workflows/bad-id").mock(
        return_value=httpx.Response(404, json={"message": "Not found"})
    )
    result = await client.get("/workflows/bad-id")
    assert result["error"] == "Not found"
    assert result["status_code"] == 404


@pytest.mark.asyncio
async def test_401_returns_error(client):
    respx.get("http://n8n-test:5678/api/v1/workflows").mock(
        return_value=httpx.Response(401, json={"message": "Unauthorized"})
    )
    result = await client.get("/workflows")
    assert result["status_code"] == 401


@pytest.mark.asyncio
async def test_204_returns_success(client):
    respx.delete("http://n8n-test:5678/api/v1/variables/v1").mock(
        return_value=httpx.Response(204)
    )
    result = await client.delete("/variables/v1")
    assert result == {"status": "success"}


# -- Pagination --------------------------------------------------------------

@pytest.mark.asyncio
async def test_paginate_single_page(client):
    respx.get("http://n8n-test:5678/api/v1/workflows").mock(
        return_value=httpx.Response(200, json={
            "data": [{"id": "1"}, {"id": "2"}],
            "nextCursor": None,
        })
    )
    items = await client.paginate("/workflows")
    assert len(items) == 2
    assert items[0]["id"] == "1"


@pytest.mark.asyncio
async def test_paginate_multi_page(client):
    respx.get("http://n8n-test:5678/api/v1/tags").mock(
        side_effect=[
            httpx.Response(200, json={
                "data": [{"id": "1"}],
                "nextCursor": "cursor-abc",
            }),
            httpx.Response(200, json={
                "data": [{"id": "2"}],
                "nextCursor": None,
            }),
        ]
    )
    items = await client.paginate("/tags", limit=50)
    assert len(items) == 2


@pytest.mark.asyncio
async def test_paginate_error_propagates(client):
    respx.get("http://n8n-test:5678/api/v1/workflows").mock(
        return_value=httpx.Response(401, json={"message": "Unauthorized"})
    )
    items = await client.paginate("/workflows")
    assert len(items) == 1
    assert "error" in items[0]


# -- Write guard -------------------------------------------------------------

def test_write_guard_enabled(client):
    assert client.require_write() is None


def test_write_guard_disabled(readonly):
    result = readonly.require_write()
    assert result == WRITE_DISABLED
    parsed = json.loads(result)
    assert "Write operations are disabled" in parsed["error"]
