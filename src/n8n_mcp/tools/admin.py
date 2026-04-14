"""Admin and system tools."""

from __future__ import annotations

import json
from typing import Any

from n8n_mcp.client import N8NClient


async def generate_audit(
    client: N8NClient,
    categories: list[str] | None = None,
    days_abandoned_workflow: int | None = None,
) -> str:
    """Generate a security audit for the N8N instance.

    Checks for: unused credentials, SQL injection risks in nodes, unprotected webhooks,
    community nodes, filesystem access, and more.

    Args:
        client: The N8N API client.
        categories: Optional list of categories to audit: 'credentials', 'database', 'nodes', 'filesystem', 'instance'. Defaults to all.
        days_abandoned_workflow: Days after which an unexecuted workflow is considered abandoned.

    Returns:
        JSON audit report with risk findings per category.
    """
    body: dict[str, Any] = {}
    opts: dict[str, Any] = {}
    if categories:
        opts["categories"] = categories
    if days_abandoned_workflow is not None:
        opts["daysAbandonedWorkflow"] = days_abandoned_workflow
    if opts:
        body["additionalOptions"] = opts

    data = await client.post("/audit", body=body if body else None)
    return json.dumps(data, default=str, indent=2)


async def discover_capabilities(
    client: N8NClient,
    resource: str | None = None,
    operation: str | None = None,
    include_schemas: bool = False,
) -> str:
    """Discover what API capabilities are available based on the current API key's scopes.

    This is a smart introspection tool — call it first to understand what operations the AI can perform.

    Args:
        client: The N8N API client.
        resource: Filter to a specific resource (e.g., 'workflow', 'tags', 'credential').
        operation: Filter to a specific operation (e.g., 'read', 'create', 'list').
        include_schemas: If true, include request body schemas per endpoint.

    Returns:
        JSON object with available resources, operations, and endpoints.
    """
    params: dict[str, Any] = {}
    if resource:
        params["resource"] = resource
    if operation:
        params["operation"] = operation
    if include_schemas:
        params["include"] = "schemas"
    data = await client.get("/discover", **params)
    return json.dumps(data, default=str, indent=2)


async def source_control_pull(
    client: N8NClient,
    force: bool = False,
) -> str:
    """Pull changes from the connected Git repository. Requires write_mode and source control to be configured.

    Args:
        client: The N8N API client.
        force: If true, overwrite local changes with remote.

    Returns:
        JSON with import results (workflows/credentials/variables updated).
    """
    if err := client.require_write():
        return err
    body: dict[str, Any] = {"force": force}
    data = await client.post("/source-control/pull", body=body)
    return json.dumps(data, default=str, indent=2)
