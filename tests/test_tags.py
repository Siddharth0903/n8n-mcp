"""Tests for tag tools."""

from __future__ import annotations

import json

import httpx
import pytest
import respx

from n8n_mcp.tools import tags
from tests.conftest import SAMPLE_TAG


@pytest.mark.asyncio
async def test_list_tags(mock_client):
    respx.get("http://n8n-test:5678/api/v1/tags").mock(
        return_value=httpx.Response(200, json={"data": [SAMPLE_TAG], "nextCursor": None})
    )
    result = json.loads(await tags.list_tags(mock_client))
    assert len(result) == 1
    assert result[0]["name"] == "production"


@pytest.mark.asyncio
async def test_get_tag(mock_client):
    respx.get("http://n8n-test:5678/api/v1/tags/tag-1").mock(
        return_value=httpx.Response(200, json=SAMPLE_TAG)
    )
    result = json.loads(await tags.get_tag(mock_client, "tag-1"))
    assert result["id"] == "tag-1"


@pytest.mark.asyncio
async def test_create_tag_requires_write(readonly_client):
    result = json.loads(await tags.create_tag(readonly_client, "new-tag"))
    assert "disabled" in result["error"]


@pytest.mark.asyncio
async def test_create_tag(mock_client):
    respx.post("http://n8n-test:5678/api/v1/tags").mock(
        return_value=httpx.Response(201, json={"id": "tag-new", "name": "new-tag"})
    )
    result = json.loads(await tags.create_tag(mock_client, "new-tag"))
    assert result["name"] == "new-tag"


@pytest.mark.asyncio
async def test_update_tag(mock_client):
    respx.put("http://n8n-test:5678/api/v1/tags/tag-1").mock(
        return_value=httpx.Response(200, json={"id": "tag-1", "name": "renamed"})
    )
    result = json.loads(await tags.update_tag(mock_client, "tag-1", "renamed"))
    assert result["name"] == "renamed"
