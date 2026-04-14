"""Tests for data table tools."""

from __future__ import annotations

import json

import httpx
import pytest
import respx

from n8n_mcp.tools import data_tables
from tests.conftest import SAMPLE_DATA_TABLE


@pytest.mark.asyncio
async def test_list_data_tables(mock_client):
    respx.get("http://n8n-test:5678/api/v1/data-tables").mock(
        return_value=httpx.Response(200, json={"data": [SAMPLE_DATA_TABLE], "nextCursor": None})
    )
    result = json.loads(await data_tables.list_data_tables(mock_client))
    assert len(result) == 1
    assert result[0]["name"] == "customers"


@pytest.mark.asyncio
async def test_get_data_table(mock_client):
    respx.get("http://n8n-test:5678/api/v1/data-tables/dt-1").mock(
        return_value=httpx.Response(200, json=SAMPLE_DATA_TABLE)
    )
    result = json.loads(await data_tables.get_data_table(mock_client, "dt-1"))
    assert result["id"] == "dt-1"
    assert len(result["columns"]) == 2


@pytest.mark.asyncio
async def test_create_data_table_requires_write(readonly_client):
    result = json.loads(await data_tables.create_data_table(
        readonly_client, "test", [{"name": "col", "type": "string"}]
    ))
    assert "disabled" in result["error"]


@pytest.mark.asyncio
async def test_create_data_table(mock_client):
    respx.post("http://n8n-test:5678/api/v1/data-tables").mock(
        return_value=httpx.Response(201, json={**SAMPLE_DATA_TABLE, "id": "dt-new"})
    )
    result = json.loads(await data_tables.create_data_table(
        mock_client, "customers", [{"name": "email", "type": "string"}]
    ))
    assert result["id"] == "dt-new"


@pytest.mark.asyncio
async def test_query_table_rows(mock_client):
    rows = [{"id": 1, "email": "a@b.com", "status": "active"}]
    respx.get("http://n8n-test:5678/api/v1/data-tables/dt-1/rows").mock(
        return_value=httpx.Response(200, json={"data": rows, "nextCursor": None})
    )
    result = json.loads(await data_tables.query_table_rows(mock_client, "dt-1"))
    assert len(result) == 1
    assert result[0]["email"] == "a@b.com"


@pytest.mark.asyncio
async def test_query_table_rows_with_search(mock_client):
    respx.get("http://n8n-test:5678/api/v1/data-tables/dt-1/rows").mock(
        return_value=httpx.Response(200, json={"data": [], "nextCursor": None})
    )
    await data_tables.query_table_rows(mock_client, "dt-1", search="test")
    assert "search=test" in str(respx.calls[0].request.url)


@pytest.mark.asyncio
async def test_insert_table_rows_requires_write(readonly_client):
    result = json.loads(await data_tables.insert_table_rows(
        readonly_client, "dt-1", [{"email": "a@b.com"}]
    ))
    assert "disabled" in result["error"]


@pytest.mark.asyncio
async def test_insert_table_rows(mock_client):
    respx.post("http://n8n-test:5678/api/v1/data-tables/dt-1/rows").mock(
        return_value=httpx.Response(200, json=[{"id": 1, "email": "a@b.com"}])
    )
    result = json.loads(await data_tables.insert_table_rows(
        mock_client, "dt-1", [{"email": "a@b.com"}]
    ))
    assert result[0]["email"] == "a@b.com"
