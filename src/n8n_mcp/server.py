"""N8N MCP Server — FastMCP setup, lifespan, and all tool/resource/prompt registrations."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from mcp.server.fastmcp import FastMCP, Context

from n8n_mcp.client import N8NClient
from n8n_mcp.config import settings
from n8n_mcp.tools import workflows, executions, credentials, tags, variables, data_tables, admin
from n8n_mcp.resources import browse
from n8n_mcp.prompts.templates import PROMPTS


# ---------------------------------------------------------------------------
# Lifespan — create/destroy the N8N HTTP client
# ---------------------------------------------------------------------------

@asynccontextmanager
async def app_lifespan(server: FastMCP) -> AsyncIterator[dict[str, Any]]:
    client = N8NClient(settings)
    try:
        yield {"client": client}
    finally:
        await client.close()


mcp = FastMCP(
    "n8n-mcp",
    instructions=(
        "The most comprehensive N8N MCP server — 43 tools covering workflows, "
        "executions, credentials, tags, variables, data tables, security audits, "
        "and more. Includes double-tested workflow creation with automatic "
        "structural validation, dual execution passes, and consistency checks."
    ),
    lifespan=app_lifespan,
)


def _client(ctx: Context) -> N8NClient:
    return ctx.request_context.lifespan_context["client"]


# ===========================================================================
# TOOLS — Workflows (13)
# ===========================================================================

@mcp.tool()
async def list_workflows(
    ctx: Context,
    active: bool | None = None,
    tags: str | None = None,
    name: str | None = None,
    project_id: str | None = None,
    limit: int | None = None,
) -> str:
    """List all workflows with optional filtering by active status, tags, name, or project."""
    return await workflows.list_workflows(_client(ctx), active, tags, name, project_id, limit)


@mcp.tool()
async def get_workflow(ctx: Context, workflow_id: str) -> str:
    """Get detailed information about a specific workflow including its nodes, connections, and settings."""
    return await workflows.get_workflow(_client(ctx), workflow_id)


@mcp.tool()
async def create_workflow(
    ctx: Context,
    name: str,
    nodes: list[dict[str, Any]],
    connections: dict[str, Any],
    settings: dict[str, Any] | None = None,
) -> str:
    """Create a new workflow. Requires write_mode to be enabled."""
    return await workflows.create_workflow(_client(ctx), name, nodes, connections, settings)


@mcp.tool()
async def update_workflow(
    ctx: Context,
    workflow_id: str,
    name: str | None = None,
    nodes: list[dict[str, Any]] | None = None,
    connections: dict[str, Any] | None = None,
    settings: dict[str, Any] | None = None,
) -> str:
    """Update an existing workflow. Requires write_mode."""
    return await workflows.update_workflow(_client(ctx), workflow_id, name, nodes, connections, settings)


@mcp.tool()
async def delete_workflow(ctx: Context, workflow_id: str) -> str:
    """Delete a workflow. Requires write_mode."""
    return await workflows.delete_workflow(_client(ctx), workflow_id)


@mcp.tool()
async def activate_workflow(ctx: Context, workflow_id: str, version_id: str | None = None) -> str:
    """Activate (publish) a workflow so its triggers start running. Requires write_mode."""
    return await workflows.activate_workflow(_client(ctx), workflow_id, version_id)


@mcp.tool()
async def deactivate_workflow(ctx: Context, workflow_id: str) -> str:
    """Deactivate a workflow so its triggers stop running. Requires write_mode."""
    return await workflows.deactivate_workflow(_client(ctx), workflow_id)


@mcp.tool()
async def get_workflow_version(ctx: Context, workflow_id: str, version_id: str) -> str:
    """Retrieve a specific version of a workflow from the version history."""
    return await workflows.get_workflow_version(_client(ctx), workflow_id, version_id)


@mcp.tool()
async def get_workflow_tags(ctx: Context, workflow_id: str) -> str:
    """Get all tags assigned to a workflow."""
    return await workflows.get_workflow_tags(_client(ctx), workflow_id)


@mcp.tool()
async def update_workflow_tags(ctx: Context, workflow_id: str, tag_ids: list[str]) -> str:
    """Replace all tags on a workflow. Requires write_mode."""
    return await workflows.update_workflow_tags(_client(ctx), workflow_id, tag_ids)


@mcp.tool()
async def execute_workflow(
    ctx: Context, workflow_id: str, test_data: dict[str, Any] | None = None
) -> str:
    """Execute a workflow with optional test data for end-to-end validation. Requires write_mode."""
    return await workflows.execute_workflow(_client(ctx), workflow_id, test_data)


@mcp.tool()
async def trigger_webhook_test(
    ctx: Context,
    webhook_path: str,
    test_data: dict[str, Any] | None = None,
    method: str = "POST",
) -> str:
    """Trigger a workflow via its webhook URL with test data. Workflow must be active."""
    return await workflows.trigger_webhook_test(_client(ctx), webhook_path, test_data, method)


@mcp.tool()
async def create_and_validate_workflow(
    ctx: Context,
    name: str,
    nodes: list[dict[str, Any]],
    connections: dict[str, Any],
    settings: dict[str, Any] | None = None,
    test_data: dict[str, Any] | None = None,
) -> str:
    """Create a workflow with automatic double-validation: structural check, two execution
    passes, and consistency comparison. Returns a comprehensive PASS/FAIL report.
    Provide test_data for meaningful functional testing. Requires write_mode."""
    return await workflows.create_and_validate_workflow(
        _client(ctx), name, nodes, connections, settings, test_data
    )


# ===========================================================================
# TOOLS — Executions (8)
# ===========================================================================

@mcp.tool()
async def list_executions(
    ctx: Context,
    workflow_id: str | None = None,
    status: str | None = None,
    project_id: str | None = None,
    include_data: bool = False,
    limit: int | None = None,
) -> str:
    """List workflow executions. Filter by workflow_id, status (success/error/running/waiting/canceled/crashed), project_id."""
    return await executions.list_executions(_client(ctx), workflow_id, status, project_id, include_data, limit)


@mcp.tool()
async def get_execution(ctx: Context, execution_id: str, include_data: bool = True) -> str:
    """Get detailed information about a specific execution, including per-node inputs and outputs."""
    return await executions.get_execution(_client(ctx), execution_id, include_data)


@mcp.tool()
async def delete_execution(ctx: Context, execution_id: str) -> str:
    """Delete an execution from the history. Requires write_mode."""
    return await executions.delete_execution(_client(ctx), execution_id)


@mcp.tool()
async def retry_execution(ctx: Context, execution_id: str, load_workflow: bool = False) -> str:
    """Retry a failed execution. Set load_workflow=true to use the latest workflow version."""
    return await executions.retry_execution(_client(ctx), execution_id, load_workflow)


@mcp.tool()
async def stop_execution(ctx: Context, execution_id: str) -> str:
    """Stop a running execution. Requires write_mode."""
    return await executions.stop_execution(_client(ctx), execution_id)


@mcp.tool()
async def stop_many_executions(
    ctx: Context,
    status: list[str],
    workflow_id: str | None = None,
    started_after: str | None = None,
    started_before: str | None = None,
) -> str:
    """Stop multiple executions matching filter criteria. Status options: 'queued', 'running', 'waiting'."""
    return await executions.stop_many_executions(_client(ctx), status, workflow_id, started_after, started_before)


@mcp.tool()
async def get_execution_tags(ctx: Context, execution_id: str) -> str:
    """Get annotation tags for an execution."""
    return await executions.get_execution_tags(_client(ctx), execution_id)


@mcp.tool()
async def update_execution_tags(ctx: Context, execution_id: str, tag_ids: list[str]) -> str:
    """Update annotation tags on an execution. Requires write_mode."""
    return await executions.update_execution_tags(_client(ctx), execution_id, tag_ids)


# ===========================================================================
# TOOLS — Credentials (5)
# ===========================================================================

@mcp.tool()
async def list_credentials(ctx: Context, limit: int | None = None) -> str:
    """List all credentials (metadata only — secrets are never exposed)."""
    return await credentials.list_credentials(_client(ctx), limit)


@mcp.tool()
async def create_credential(
    ctx: Context, name: str, credential_type: str, data: dict[str, Any]
) -> str:
    """Create a new credential. Use get_credential_schema to discover required fields first."""
    return await credentials.create_credential(_client(ctx), name, credential_type, data)


@mcp.tool()
async def update_credential(
    ctx: Context, credential_id: str, name: str | None = None, data: dict[str, Any] | None = None
) -> str:
    """Update an existing credential. Requires write_mode."""
    return await credentials.update_credential(_client(ctx), credential_id, name, data)


@mcp.tool()
async def delete_credential(ctx: Context, credential_id: str) -> str:
    """Delete a credential. Requires write_mode."""
    return await credentials.delete_credential(_client(ctx), credential_id)


@mcp.tool()
async def get_credential_schema(ctx: Context, credential_type: str) -> str:
    """Get the required fields for a credential type (e.g., 'slackApi', 'githubApi')."""
    return await credentials.get_credential_schema(_client(ctx), credential_type)


# ===========================================================================
# TOOLS — Tags (5)
# ===========================================================================

@mcp.tool()
async def list_tags(ctx: Context, limit: int | None = None) -> str:
    """List all tags in the instance."""
    return await tags.list_tags(_client(ctx), limit)


@mcp.tool()
async def get_tag(ctx: Context, tag_id: str) -> str:
    """Get a specific tag by ID."""
    return await tags.get_tag(_client(ctx), tag_id)


@mcp.tool()
async def create_tag(ctx: Context, name: str) -> str:
    """Create a new tag. Requires write_mode."""
    return await tags.create_tag(_client(ctx), name)


@mcp.tool()
async def update_tag(ctx: Context, tag_id: str, name: str) -> str:
    """Rename a tag. Requires write_mode."""
    return await tags.update_tag(_client(ctx), tag_id, name)


@mcp.tool()
async def delete_tag(ctx: Context, tag_id: str) -> str:
    """Delete a tag. Requires write_mode."""
    return await tags.delete_tag(_client(ctx), tag_id)


# ===========================================================================
# TOOLS — Variables (4)
# ===========================================================================

@mcp.tool()
async def list_variables(ctx: Context, limit: int | None = None, project_id: str | None = None) -> str:
    """List all instance variables — key-value pairs accessible across all workflows."""
    return await variables.list_variables(_client(ctx), limit, project_id)


@mcp.tool()
async def create_variable(ctx: Context, key: str, value: str) -> str:
    """Create a new instance variable. Requires write_mode."""
    return await variables.create_variable(_client(ctx), key, value)


@mcp.tool()
async def update_variable(ctx: Context, variable_id: str, key: str, value: str) -> str:
    """Update an existing instance variable. Requires write_mode."""
    return await variables.update_variable(_client(ctx), variable_id, key, value)


@mcp.tool()
async def delete_variable(ctx: Context, variable_id: str) -> str:
    """Delete an instance variable. Requires write_mode."""
    return await variables.delete_variable(_client(ctx), variable_id)


# ===========================================================================
# TOOLS — Data Tables (5)
# ===========================================================================

@mcp.tool()
async def list_data_tables(ctx: Context, limit: int | None = None, sort_by: str | None = None) -> str:
    """List all data tables in the instance."""
    return await data_tables.list_data_tables(_client(ctx), limit, sort_by)


@mcp.tool()
async def get_data_table(ctx: Context, table_id: str) -> str:
    """Get a data table's schema and column definitions."""
    return await data_tables.get_data_table(_client(ctx), table_id)


@mcp.tool()
async def create_data_table(ctx: Context, name: str, columns: list[dict[str, str]]) -> str:
    """Create a new data table. Columns need 'name' and 'type' (string/number/boolean/dateTime)."""
    return await data_tables.create_data_table(_client(ctx), name, columns)


@mcp.tool()
async def query_table_rows(
    ctx: Context,
    table_id: str,
    filter_json: str | None = None,
    sort_by: str | None = None,
    search: str | None = None,
    limit: int | None = None,
) -> str:
    """Query rows from a data table with optional filtering, sorting, and full-text search."""
    return await data_tables.query_table_rows(_client(ctx), table_id, filter_json, sort_by, search, limit)


@mcp.tool()
async def insert_table_rows(ctx: Context, table_id: str, rows: list[dict[str, Any]]) -> str:
    """Insert rows into a data table. Each row is a dict of column_name: value. Requires write_mode."""
    return await data_tables.insert_table_rows(_client(ctx), table_id, rows)


# ===========================================================================
# TOOLS — Admin (3)
# ===========================================================================

@mcp.tool()
async def generate_audit(
    ctx: Context,
    categories: list[str] | None = None,
    days_abandoned_workflow: int | None = None,
) -> str:
    """Generate a security audit. Categories: credentials, database, nodes, filesystem, instance."""
    return await admin.generate_audit(_client(ctx), categories, days_abandoned_workflow)


@mcp.tool()
async def discover_capabilities(
    ctx: Context,
    resource: str | None = None,
    operation: str | None = None,
    include_schemas: bool = False,
) -> str:
    """Discover available API capabilities based on the current API key's scopes."""
    return await admin.discover_capabilities(_client(ctx), resource, operation, include_schemas)


@mcp.tool()
async def source_control_pull(ctx: Context, force: bool = False) -> str:
    """Pull changes from the connected Git repository. Requires write_mode and source control configured."""
    return await admin.source_control_pull(_client(ctx), force)


# ===========================================================================
# RESOURCES (6)
# ===========================================================================

@mcp.resource("n8n://workflows")
async def workflows_resource(ctx: Context) -> str:
    """Browse all workflows — name, ID, active status, tags."""
    return await browse.get_workflows(_client(ctx))


@mcp.resource("n8n://workflows/{workflow_id}")
async def workflow_detail_resource(ctx: Context, workflow_id: str) -> str:
    """Browse a specific workflow's full structure."""
    return await browse.get_workflow_detail(_client(ctx), workflow_id)


@mcp.resource("n8n://workflows/{workflow_id}/executions")
async def workflow_executions_resource(ctx: Context, workflow_id: str) -> str:
    """Browse execution history for a workflow."""
    return await browse.get_workflow_executions(_client(ctx), workflow_id)


@mcp.resource("n8n://executions/{execution_id}")
async def execution_detail_resource(ctx: Context, execution_id: str) -> str:
    """Browse a specific execution's details."""
    return await browse.get_execution_detail(_client(ctx), execution_id)


@mcp.resource("n8n://variables")
async def variables_resource(ctx: Context) -> str:
    """Browse all instance variables."""
    return await browse.get_variables(_client(ctx))


@mcp.resource("n8n://data-tables")
async def data_tables_resource(ctx: Context) -> str:
    """Browse all data tables with schemas."""
    return await browse.get_data_tables(_client(ctx))


# ===========================================================================
# PROMPTS (8)
# ===========================================================================

@mcp.prompt()
def debug_workflow(workflow_id: str) -> str:
    """Step-by-step guide to debug a failing workflow."""
    return PROMPTS["debug_workflow"]["template"].format(workflow_id=workflow_id)


@mcp.prompt()
def workflow_health_check() -> str:
    """Audit all workflows for health issues and security risks."""
    return PROMPTS["workflow_health_check"]["template"]


@mcp.prompt()
def execution_report(workflow_id: str) -> str:
    """Generate execution analytics for a specific workflow."""
    return PROMPTS["execution_report"]["template"].format(workflow_id=workflow_id)


@mcp.prompt()
def find_workflow(description: str) -> str:
    """Find a workflow matching a natural language description."""
    return PROMPTS["find_workflow"]["template"].format(description=description)


@mcp.prompt()
def data_audit(table_id: str) -> str:
    """Analyze a data table's structure and contents."""
    return PROMPTS["data_audit"]["template"].format(table_id=table_id)


@mcp.prompt()
def security_review() -> str:
    """Run a full security review of the N8N instance."""
    return PROMPTS["security_review"]["template"]


@mcp.prompt()
def create_and_test_workflow(description: str, test_data: str = "none provided") -> str:
    """Create a new workflow with full testing and validation before client delivery."""
    return PROMPTS["create_and_test_workflow"]["template"].format(
        description=description, test_data=test_data
    )


@mcp.prompt()
def validate_workflow(workflow_id: str, test_data: str = "none provided") -> str:
    """Validate an existing workflow end-to-end: structure, credentials, history, and live test."""
    return PROMPTS["validate_workflow"]["template"].format(
        workflow_id=workflow_id, test_data=test_data
    )


# ===========================================================================
# Entry point
# ===========================================================================

def main():
    mcp.run()


if __name__ == "__main__":
    main()
