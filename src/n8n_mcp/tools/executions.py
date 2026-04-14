"""Execution management tools."""

from __future__ import annotations

import json
from typing import Any

from n8n_mcp.client import N8NClient


async def list_executions(
    client: N8NClient,
    workflow_id: str | None = None,
    status: str | None = None,
    project_id: str | None = None,
    include_data: bool = False,
    limit: int | None = None,
) -> str:
    """List workflow executions with optional filtering.

    Args:
        client: The N8N API client.
        workflow_id: Filter by workflow ID.
        status: Filter by status: success, error, running, waiting, canceled, crashed, new, unknown.
        project_id: Filter by project ID.
        include_data: If true, include full execution data (node inputs/outputs).
        limit: Maximum number of executions to return.

    Returns:
        JSON array of executions.
    """
    items = await client.paginate(
        "/executions",
        limit=limit,
        workflowId=workflow_id,
        status=status,
        projectId=project_id,
        includeData=include_data if include_data else None,
    )
    return json.dumps(items, default=str, indent=2)


async def get_execution(
    client: N8NClient,
    execution_id: str,
    include_data: bool = True,
) -> str:
    """Get detailed information about a specific execution, including per-node inputs and outputs.

    Args:
        client: The N8N API client.
        execution_id: The execution ID.
        include_data: If true, include full execution data with node I/O. Default true.

    Returns:
        JSON object with the execution details.
    """
    params: dict[str, Any] = {}
    if include_data:
        params["includeData"] = True
    data = await client.get(f"/executions/{execution_id}", **params)
    return json.dumps(data, default=str, indent=2)


async def delete_execution(client: N8NClient, execution_id: str) -> str:
    """Delete an execution from the history. Requires write_mode.

    Args:
        client: The N8N API client.
        execution_id: The execution ID to delete.

    Returns:
        JSON object with the deleted execution.
    """
    if err := client.require_write():
        return err
    data = await client.delete(f"/executions/{execution_id}")
    return json.dumps(data, default=str, indent=2)


async def retry_execution(
    client: N8NClient,
    execution_id: str,
    load_workflow: bool = False,
) -> str:
    """Retry a failed or stopped execution. Requires write_mode.

    Args:
        client: The N8N API client.
        execution_id: The execution ID to retry.
        load_workflow: If true, retry with the latest workflow version instead of the original.

    Returns:
        JSON object with the retried execution.
    """
    if err := client.require_write():
        return err
    body: dict[str, Any] | None = None
    if load_workflow:
        body = {"loadWorkflow": True}
    data = await client.post(f"/executions/{execution_id}/retry", body=body)
    return json.dumps(data, default=str, indent=2)


async def stop_execution(client: N8NClient, execution_id: str) -> str:
    """Stop a running execution. Requires write_mode.

    Args:
        client: The N8N API client.
        execution_id: The execution ID to stop.

    Returns:
        JSON object with the stopped execution.
    """
    if err := client.require_write():
        return err
    data = await client.post(f"/executions/{execution_id}/stop")
    return json.dumps(data, default=str, indent=2)


async def stop_many_executions(
    client: N8NClient,
    status: list[str],
    workflow_id: str | None = None,
    started_after: str | None = None,
    started_before: str | None = None,
) -> str:
    """Stop multiple executions matching filter criteria. Requires write_mode.

    Args:
        client: The N8N API client.
        status: List of statuses to stop: 'queued', 'running', 'waiting'.
        workflow_id: Optional workflow ID to filter.
        started_after: Only stop executions started after this ISO datetime.
        started_before: Only stop executions started before this ISO datetime.

    Returns:
        JSON object with the count of stopped executions.
    """
    if err := client.require_write():
        return err
    body: dict[str, Any] = {"status": status}
    if workflow_id:
        body["workflowId"] = workflow_id
    if started_after:
        body["startedAfter"] = started_after
    if started_before:
        body["startedBefore"] = started_before
    data = await client.post("/executions/stop", body=body)
    return json.dumps(data, default=str, indent=2)


async def get_execution_tags(client: N8NClient, execution_id: str) -> str:
    """Get annotation tags for an execution.

    Args:
        client: The N8N API client.
        execution_id: The execution ID.

    Returns:
        JSON array of annotation tags.
    """
    data = await client.get(f"/executions/{execution_id}/tags")
    return json.dumps(data, default=str, indent=2)


async def update_execution_tags(
    client: N8NClient, execution_id: str, tag_ids: list[str]
) -> str:
    """Update annotation tags on an execution. Requires write_mode.

    Args:
        client: The N8N API client.
        execution_id: The execution ID.
        tag_ids: List of tag IDs to assign.

    Returns:
        JSON array of tags after update.
    """
    if err := client.require_write():
        return err
    data = await client.put(
        f"/executions/{execution_id}/tags",
        body=[{"id": tid} for tid in tag_ids],
    )
    return json.dumps(data, default=str, indent=2)
