"""Variable management tools."""

from __future__ import annotations

import json

from n8n_mcp.client import N8NClient


async def list_variables(
    client: N8NClient,
    limit: int | None = None,
    project_id: str | None = None,
) -> str:
    """List all instance variables. Variables are key-value pairs accessible across all workflows.

    Args:
        client: The N8N API client.
        limit: Maximum number of variables to return.
        project_id: Optional project ID to filter by.

    Returns:
        JSON array of variables with key, value, and type.
    """
    items = await client.paginate(
        "/variables", limit=limit, projectId=project_id
    )
    return json.dumps(items, default=str, indent=2)


async def create_variable(
    client: N8NClient, key: str, value: str
) -> str:
    """Create a new instance variable. Requires write_mode.

    Args:
        client: The N8N API client.
        key: The variable key.
        value: The variable value.

    Returns:
        JSON with operation status.
    """
    if err := client.require_write():
        return err
    data = await client.post("/variables", body={"key": key, "value": value})
    return json.dumps(data, default=str, indent=2)


async def update_variable(
    client: N8NClient, variable_id: str, key: str, value: str
) -> str:
    """Update an existing instance variable. Requires write_mode.

    Args:
        client: The N8N API client.
        variable_id: The variable ID to update.
        key: The variable key.
        value: The new variable value.

    Returns:
        JSON with operation status.
    """
    if err := client.require_write():
        return err
    data = await client.put(
        f"/variables/{variable_id}", body={"key": key, "value": value}
    )
    return json.dumps(data, default=str, indent=2)


async def delete_variable(client: N8NClient, variable_id: str) -> str:
    """Delete an instance variable. Requires write_mode.

    Args:
        client: The N8N API client.
        variable_id: The variable ID to delete.

    Returns:
        JSON object confirming deletion.
    """
    if err := client.require_write():
        return err
    data = await client.delete(f"/variables/{variable_id}")
    return json.dumps(data, default=str, indent=2)
