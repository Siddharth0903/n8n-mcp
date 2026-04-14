"""MCP Resources — browsable N8N state."""

from __future__ import annotations

import json

from n8n_mcp.client import N8NClient


async def get_workflows(client: N8NClient) -> str:
    """Resource: browse all workflows."""
    items = await client.paginate("/workflows")
    summary = [
        {
            "id": w.get("id"),
            "name": w.get("name"),
            "active": w.get("active"),
            "tags": [t.get("name") for t in w.get("tags", [])],
            "createdAt": w.get("createdAt"),
            "updatedAt": w.get("updatedAt"),
        }
        for w in items
        if isinstance(w, dict) and "id" in w
    ]
    return json.dumps(summary, default=str, indent=2)


async def get_workflow_detail(client: N8NClient, workflow_id: str) -> str:
    """Resource: browse a specific workflow's structure."""
    data = await client.get(f"/workflows/{workflow_id}")
    return json.dumps(data, default=str, indent=2)


async def get_workflow_executions(
    client: N8NClient, workflow_id: str
) -> str:
    """Resource: browse execution history for a workflow."""
    items = await client.paginate(
        "/executions", workflowId=workflow_id, limit=50
    )
    return json.dumps(items, default=str, indent=2)


async def get_execution_detail(client: N8NClient, execution_id: str) -> str:
    """Resource: browse a specific execution's details."""
    data = await client.get(f"/executions/{execution_id}", includeData=True)
    return json.dumps(data, default=str, indent=2)


async def get_variables(client: N8NClient) -> str:
    """Resource: browse all instance variables."""
    items = await client.paginate("/variables")
    return json.dumps(items, default=str, indent=2)


async def get_data_tables(client: N8NClient) -> str:
    """Resource: browse all data tables with schemas."""
    items = await client.paginate("/data-tables")
    return json.dumps(items, default=str, indent=2)
