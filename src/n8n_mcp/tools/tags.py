"""Tag management tools."""

from __future__ import annotations

import json

from n8n_mcp.client import N8NClient


async def list_tags(client: N8NClient, limit: int | None = None) -> str:
    """List all tags in the instance.

    Args:
        client: The N8N API client.
        limit: Maximum number of tags to return.

    Returns:
        JSON array of tags with id and name.
    """
    items = await client.paginate("/tags", limit=limit)
    return json.dumps(items, default=str, indent=2)


async def get_tag(client: N8NClient, tag_id: str) -> str:
    """Get a specific tag by ID.

    Args:
        client: The N8N API client.
        tag_id: The tag ID.

    Returns:
        JSON object with the tag.
    """
    data = await client.get(f"/tags/{tag_id}")
    return json.dumps(data, default=str, indent=2)


async def create_tag(client: N8NClient, name: str) -> str:
    """Create a new tag. Requires write_mode.

    Args:
        client: The N8N API client.
        name: The tag name.

    Returns:
        JSON object with the created tag.
    """
    if err := client.require_write():
        return err
    data = await client.post("/tags", body={"name": name})
    return json.dumps(data, default=str, indent=2)


async def update_tag(client: N8NClient, tag_id: str, name: str) -> str:
    """Rename a tag. Requires write_mode.

    Args:
        client: The N8N API client.
        tag_id: The tag ID to update.
        name: The new tag name.

    Returns:
        JSON object with the updated tag.
    """
    if err := client.require_write():
        return err
    data = await client.put(f"/tags/{tag_id}", body={"name": name})
    return json.dumps(data, default=str, indent=2)


async def delete_tag(client: N8NClient, tag_id: str) -> str:
    """Delete a tag. Requires write_mode.

    Args:
        client: The N8N API client.
        tag_id: The tag ID to delete.

    Returns:
        JSON object confirming deletion.
    """
    if err := client.require_write():
        return err
    data = await client.delete(f"/tags/{tag_id}")
    return json.dumps(data, default=str, indent=2)
