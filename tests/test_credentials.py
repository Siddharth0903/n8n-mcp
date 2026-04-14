"""Tests for credential tools."""

from __future__ import annotations

import json

import httpx
import pytest
import respx

from n8n_mcp.tools import credentials
from tests.conftest import SAMPLE_CREDENTIAL


@pytest.mark.asyncio
async def test_list_credentials(mock_client):
    respx.get("http://n8n-test:5678/api/v1/credentials").mock(
        return_value=httpx.Response(200, json={"data": [SAMPLE_CREDENTIAL], "nextCursor": None})
    )
    result = json.loads(await credentials.list_credentials(mock_client))
    assert len(result) == 1
    assert result[0]["type"] == "slackApi"


@pytest.mark.asyncio
async def test_create_credential_requires_write(readonly_client):
    result = json.loads(await credentials.create_credential(
        readonly_client, "Slack", "slackApi", {"token": "xoxb-test"}
    ))
    assert "disabled" in result["error"]


@pytest.mark.asyncio
async def test_create_credential(mock_client):
    respx.post("http://n8n-test:5678/api/v1/credentials").mock(
        return_value=httpx.Response(200, json={**SAMPLE_CREDENTIAL, "id": "cred-new"})
    )
    result = json.loads(await credentials.create_credential(
        mock_client, "Slack", "slackApi", {"token": "xoxb-test"}
    ))
    assert result["id"] == "cred-new"


@pytest.mark.asyncio
async def test_get_credential_schema(mock_client):
    schema = {"type": "object", "properties": {"apiKey": {"type": "string"}}, "required": ["apiKey"]}
    respx.get("http://n8n-test:5678/api/v1/credentials/schema/freshdeskApi").mock(
        return_value=httpx.Response(200, json=schema)
    )
    result = json.loads(await credentials.get_credential_schema(mock_client, "freshdeskApi"))
    assert "apiKey" in result["properties"]


@pytest.mark.asyncio
async def test_delete_credential_requires_write(readonly_client):
    result = json.loads(await credentials.delete_credential(readonly_client, "cred-1"))
    assert "disabled" in result["error"]
