"""Data Table tools — N8N's built-in database tables."""

from __future__ import annotations

import json
from typing import Any

from n8n_mcp.client import N8NClient


async def list_data_tables(
    client: N8NClient,
    limit: int | None = None,
    sort_by: str | None = None,
) -> str:
    """List all data tables in the instance.

    Args:
        client: The N8N API client.
        limit: Maximum number of tables to return.
        sort_by: Sort format, e.g., 'name:asc' or 'name:desc'.

    Returns:
        JSON array of data tables with id, name, and columns.
    """
    items = await client.paginate(
        "/data-tables", limit=limit, sortBy=sort_by
    )
    return json.dumps(items, default=str, indent=2)


async def get_data_table(client: N8NClient, table_id: str) -> str:
    """Get a specific data table by ID, including its column schema.

    Args:
        client: The N8N API client.
        table_id: The data table ID.

    Returns:
        JSON object with the data table details and column definitions.
    """
    data = await client.get(f"/data-tables/{table_id}")
    return json.dumps(data, default=str, indent=2)


async def create_data_table(
    client: N8NClient,
    name: str,
    columns: list[dict[str, str]],
) -> str:
    """Create a new data table. Requires write_mode.

    Args:
        client: The N8N API client.
        name: Table name.
        columns: List of column definitions, each with 'name' and 'type' (string, number, boolean, dateTime).

    Returns:
        JSON object with the created data table.
    """
    if err := client.require_write():
        return err
    data = await client.post(
        "/data-tables", body={"name": name, "columns": columns}
    )
    return json.dumps(data, default=str, indent=2)


async def query_table_rows(
    client: N8NClient,
    table_id: str,
    filter_json: str | None = None,
    sort_by: str | None = None,
    search: str | None = None,
    limit: int | None = None,
) -> str:
    """Query rows from a data table with optional filtering, sorting, and search.

    Args:
        client: The N8N API client.
        table_id: The data table ID.
        filter_json: JSON string of filter conditions, e.g., '{"type":"and","filters":[{"columnName":"status","condition":"eq","value":"active"}]}'.
        sort_by: Sort format, e.g., 'columnName:asc'.
        search: Full-text search across all string columns.
        limit: Maximum number of rows to return.

    Returns:
        JSON array of rows.
    """
    params: dict[str, Any] = {}
    if filter_json:
        params["filter"] = filter_json
    if sort_by:
        params["sortBy"] = sort_by
    if search:
        params["search"] = search

    items = await client.paginate(
        f"/data-tables/{table_id}/rows", limit=limit, **params
    )
    return json.dumps(items, default=str, indent=2)


async def insert_table_rows(
    client: N8NClient,
    table_id: str,
    rows: list[dict[str, Any]],
) -> str:
    """Insert one or more rows into a data table. Requires write_mode.

    Args:
        client: The N8N API client.
        table_id: The data table ID.
        rows: List of row objects where keys are column names.

    Returns:
        JSON with the inserted rows or count.
    """
    if err := client.require_write():
        return err
    data = await client.post(
        f"/data-tables/{table_id}/rows",
        body={"data": rows, "returnType": "all"},
    )
    return json.dumps(data, default=str, indent=2)
