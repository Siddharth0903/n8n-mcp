"""Credential management tools."""

from __future__ import annotations

import json
from typing import Any

from n8n_mcp.client import N8NClient


async def list_credentials(
    client: N8NClient,
    limit: int | None = None,
) -> str:
    """List all credentials in the instance. Secrets are never included — only metadata (name, type, creation date).

    Args:
        client: The N8N API client.
        limit: Maximum number of credentials to return.

    Returns:
        JSON array of credential metadata.
    """
    items = await client.paginate("/credentials", limit=limit)
    return json.dumps(items, default=str, indent=2)


async def create_credential(
    client: N8NClient,
    name: str,
    credential_type: str,
    data: dict[str, Any],
) -> str:
    """Create a new credential. Requires write_mode.

    Use get_credential_schema first to discover required fields for the credential type.

    Args:
        client: The N8N API client.
        name: Display name for the credential.
        credential_type: The credential type name (e.g., 'slackApi', 'githubApi').
        data: Credential data (API keys, secrets, etc.) matching the schema.

    Returns:
        JSON object with the created credential (ID, name, type — no secrets).
    """
    if err := client.require_write():
        return err
    body = {"name": name, "type": credential_type, "data": data}
    result = await client.post("/credentials", body=body)
    return json.dumps(result, default=str, indent=2)


async def update_credential(
    client: N8NClient,
    credential_id: str,
    name: str | None = None,
    data: dict[str, Any] | None = None,
) -> str:
    """Update an existing credential. Requires write_mode. You must be the credential owner.

    Args:
        client: The N8N API client.
        credential_id: The credential ID to update.
        name: Updated display name.
        data: Updated credential data.

    Returns:
        JSON object with the updated credential.
    """
    if err := client.require_write():
        return err
    body: dict[str, Any] = {}
    if name is not None:
        body["name"] = name
    if data is not None:
        body["data"] = data
    result = await client.patch(f"/credentials/{credential_id}", body=body)
    return json.dumps(result, default=str, indent=2)


async def delete_credential(client: N8NClient, credential_id: str) -> str:
    """Delete a credential. Requires write_mode. You must be the credential owner.

    Args:
        client: The N8N API client.
        credential_id: The credential ID to delete.

    Returns:
        JSON object with the deleted credential.
    """
    if err := client.require_write():
        return err
    result = await client.delete(f"/credentials/{credential_id}")
    return json.dumps(result, default=str, indent=2)


async def get_credential_schema(
    client: N8NClient, credential_type: str
) -> str:
    """Get the required fields and their types for a specific credential type.

    Useful for understanding what data is needed before creating a credential.

    Args:
        client: The N8N API client.
        credential_type: The credential type name (e.g., 'slackApi', 'freshdeskApi').

    Returns:
        JSON schema describing the required and optional fields.
    """
    data = await client.get(f"/credentials/schema/{credential_type}")
    return json.dumps(data, default=str, indent=2)
