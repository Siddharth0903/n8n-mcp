"""Workflow management tools."""

from __future__ import annotations

import asyncio
import json
from typing import Any

from n8n_mcp.client import N8NClient


async def list_workflows(
    client: N8NClient,
    active: bool | None = None,
    tags: str | None = None,
    name: str | None = None,
    project_id: str | None = None,
    limit: int | None = None,
) -> str:
    """List all workflows with optional filtering by active status, tags, name, or project.

    Args:
        client: The N8N API client.
        active: Filter by active status (true/false).
        tags: Comma-separated tag names to filter by.
        name: Filter workflows by name.
        project_id: Filter by project ID.
        limit: Maximum number of workflows to return.

    Returns:
        JSON array of workflows.
    """
    items = await client.paginate(
        "/workflows",
        limit=limit,
        active=active,
        tags=tags,
        name=name,
        projectId=project_id,
    )
    return json.dumps(items, default=str, indent=2)


async def get_workflow(client: N8NClient, workflow_id: str) -> str:
    """Get detailed information about a specific workflow including its nodes, connections, and settings.

    Args:
        client: The N8N API client.
        workflow_id: The workflow ID.

    Returns:
        JSON object with the full workflow definition.
    """
    data = await client.get(f"/workflows/{workflow_id}")
    return json.dumps(data, default=str, indent=2)


async def create_workflow(
    client: N8NClient,
    name: str,
    nodes: list[dict[str, Any]],
    connections: dict[str, Any],
    settings: dict[str, Any] | None = None,
) -> str:
    """Create a new workflow. Requires write_mode to be enabled.

    Args:
        client: The N8N API client.
        name: Workflow name.
        nodes: List of node objects defining the workflow steps.
        connections: Connection map between nodes.
        settings: Optional workflow settings.

    Returns:
        JSON object with the created workflow.
    """
    if err := client.require_write():
        return err
    body: dict[str, Any] = {"name": name, "nodes": nodes, "connections": connections}
    if settings:
        body["settings"] = settings
    data = await client.post("/workflows", body=body)
    return json.dumps(data, default=str, indent=2)


async def update_workflow(
    client: N8NClient,
    workflow_id: str,
    name: str | None = None,
    nodes: list[dict[str, Any]] | None = None,
    connections: dict[str, Any] | None = None,
    settings: dict[str, Any] | None = None,
) -> str:
    """Update an existing workflow. Requires write_mode to be enabled.

    If the workflow is published, the updated version is automatically re-published.

    Args:
        client: The N8N API client.
        workflow_id: The workflow ID.
        name: Updated workflow name.
        nodes: Updated node definitions.
        connections: Updated connection map.
        settings: Updated workflow settings.

    Returns:
        JSON object with the updated workflow.
    """
    if err := client.require_write():
        return err
    body: dict[str, Any] = {}
    if name is not None:
        body["name"] = name
    if nodes is not None:
        body["nodes"] = nodes
    if connections is not None:
        body["connections"] = connections
    if settings is not None:
        body["settings"] = settings
    data = await client.patch(f"/workflows/{workflow_id}", body=body)
    return json.dumps(data, default=str, indent=2)


async def delete_workflow(client: N8NClient, workflow_id: str) -> str:
    """Delete a workflow. Requires write_mode to be enabled.

    Args:
        client: The N8N API client.
        workflow_id: The workflow ID to delete.

    Returns:
        JSON object with the deleted workflow.
    """
    if err := client.require_write():
        return err
    data = await client.delete(f"/workflows/{workflow_id}")
    return json.dumps(data, default=str, indent=2)


async def activate_workflow(
    client: N8NClient,
    workflow_id: str,
    version_id: str | None = None,
) -> str:
    """Activate (publish) a workflow so its triggers start running. Requires write_mode.

    Args:
        client: The N8N API client.
        workflow_id: The workflow ID to activate.
        version_id: Optional specific version ID to activate.

    Returns:
        JSON object with the activated workflow.
    """
    if err := client.require_write():
        return err
    body: dict[str, Any] | None = None
    if version_id:
        body = {"versionId": version_id}
    data = await client.post(f"/workflows/{workflow_id}/activate", body=body)
    return json.dumps(data, default=str, indent=2)


async def deactivate_workflow(client: N8NClient, workflow_id: str) -> str:
    """Deactivate a workflow so its triggers stop running. Requires write_mode.

    Args:
        client: The N8N API client.
        workflow_id: The workflow ID to deactivate.

    Returns:
        JSON object with the deactivated workflow.
    """
    if err := client.require_write():
        return err
    data = await client.post(f"/workflows/{workflow_id}/deactivate")
    return json.dumps(data, default=str, indent=2)


async def get_workflow_version(
    client: N8NClient, workflow_id: str, version_id: str
) -> str:
    """Retrieve a specific version of a workflow from the version history.

    Args:
        client: The N8N API client.
        workflow_id: The workflow ID.
        version_id: The version ID to retrieve.

    Returns:
        JSON object with the workflow version.
    """
    data = await client.get(f"/workflows/{workflow_id}/{version_id}")
    return json.dumps(data, default=str, indent=2)


async def get_workflow_tags(client: N8NClient, workflow_id: str) -> str:
    """Get all tags assigned to a workflow.

    Args:
        client: The N8N API client.
        workflow_id: The workflow ID.

    Returns:
        JSON array of tags.
    """
    data = await client.get(f"/workflows/{workflow_id}/tags")
    return json.dumps(data, default=str, indent=2)


async def update_workflow_tags(
    client: N8NClient, workflow_id: str, tag_ids: list[str]
) -> str:
    """Replace all tags on a workflow. Requires write_mode.

    Args:
        client: The N8N API client.
        workflow_id: The workflow ID.
        tag_ids: List of tag IDs to assign.

    Returns:
        JSON array of tags after update.
    """
    if err := client.require_write():
        return err
    data = await client.put(
        f"/workflows/{workflow_id}/tags",
        body=[{"id": tid} for tid in tag_ids],
    )
    return json.dumps(data, default=str, indent=2)


async def execute_workflow(
    client: N8NClient,
    workflow_id: str,
    test_data: dict[str, Any] | None = None,
) -> str:
    """Execute a workflow with optional test data for end-to-end validation.

    Triggers a test run of the workflow via the n8n internal execution API.
    Use this after creating or updating a workflow to verify it works correctly.

    Args:
        client: The N8N API client.
        workflow_id: The workflow ID to execute.
        test_data: Optional dict of test input data to pass to the workflow trigger node.

    Returns:
        JSON object with the execution result or an error if the endpoint is unavailable.
    """
    if err := client.require_write():
        return err
    body: dict[str, Any] = {}
    if test_data:
        body["data"] = test_data
    data = await client.post(
        f"/workflows/{workflow_id}/run", body=body if body else None
    )
    return json.dumps(data, default=str, indent=2)


async def trigger_webhook_test(
    client: N8NClient,
    webhook_path: str,
    test_data: dict[str, Any] | None = None,
    method: str = "POST",
) -> str:
    """Trigger a workflow via its webhook URL with test data for validation.

    The workflow must be active for production webhooks to respond.
    The webhook_path is the path segment after /webhook/ in the URL.

    Args:
        client: The N8N API client.
        webhook_path: The webhook path (e.g., 'my-webhook' for /webhook/my-webhook).
        test_data: Optional dict of test payload to send to the webhook.
        method: HTTP method to use (default POST).

    Returns:
        JSON object with the webhook response.
    """
    data = await client.trigger_webhook(
        webhook_path, method=method, data=test_data
    )
    return json.dumps(data, default=str, indent=2)


# ---------------------------------------------------------------------------
# Helpers for create_and_validate_workflow
# ---------------------------------------------------------------------------

def _validate_structure(
    sent_nodes: list[dict[str, Any]],
    sent_connections: dict[str, Any],
    read_back: dict[str, Any],
) -> dict[str, Any]:
    """Compare the workflow read back from n8n against what was sent.

    Returns a dict with 'passed' (bool) and 'issues' (list of strings).
    """
    issues: list[str] = []

    if "error" in read_back:
        return {"passed": False, "issues": [f"Failed to read workflow back: {read_back['error']}"]}

    actual_nodes = read_back.get("nodes", [])
    actual_connections = read_back.get("connections", {})

    # Check node count
    if len(actual_nodes) != len(sent_nodes):
        issues.append(
            f"Node count mismatch: sent {len(sent_nodes)}, got {len(actual_nodes)}"
        )

    # Check every sent node exists by name and type
    actual_by_name = {n.get("name"): n for n in actual_nodes}
    for node in sent_nodes:
        name = node.get("name", "<unnamed>")
        if name not in actual_by_name:
            issues.append(f"Node '{name}' missing from saved workflow")
        elif node.get("type") and actual_by_name[name].get("type") != node["type"]:
            issues.append(
                f"Node '{name}' type mismatch: sent '{node['type']}', "
                f"got '{actual_by_name[name].get('type')}'"
            )

    # Check connection keys are present
    for source_node in sent_connections:
        if source_node not in actual_connections:
            issues.append(f"Connections from '{source_node}' missing in saved workflow")

    # Detect orphaned nodes (nodes that are neither triggers nor have incoming connections)
    connected_targets: set[str] = set()
    for _src, branches in actual_connections.items():
        if isinstance(branches, dict):
            for _branch, outputs in branches.items():
                if isinstance(outputs, list):
                    for conn_list in outputs:
                        if isinstance(conn_list, list):
                            for conn in conn_list:
                                if isinstance(conn, dict) and "node" in conn:
                                    connected_targets.add(conn["node"])
                        elif isinstance(conn_list, dict) and "node" in conn_list:
                            connected_targets.add(conn_list["node"])

    for node in actual_nodes:
        name = node.get("name", "")
        ntype = node.get("type", "")
        is_trigger = "trigger" in ntype.lower() or ntype.endswith(".start")
        is_connected = name in connected_targets or name in actual_connections
        if not is_trigger and not is_connected:
            issues.append(f"Node '{name}' appears orphaned (no connections in or out)")

    return {"passed": len(issues) == 0, "issues": issues}


async def _run_and_inspect(
    client: N8NClient,
    workflow_id: str,
    test_data: dict[str, Any] | None,
    run_label: str,
) -> dict[str, Any]:
    """Execute a workflow, wait briefly, fetch the execution, and inspect per-node results.

    Returns a dict with keys: passed, execution_id, status, node_results, issues, raw.
    """
    body: dict[str, Any] = {}
    if test_data:
        body["data"] = test_data
    exec_resp = await client.post(
        f"/workflows/{workflow_id}/run", body=body if body else None
    )

    if isinstance(exec_resp, dict) and "error" in exec_resp:
        return {
            "passed": False,
            "execution_id": None,
            "status": "error",
            "node_results": [],
            "issues": [f"{run_label}: execution request failed — {exec_resp['error']}"],
            "raw": exec_resp,
        }

    # The run endpoint may return the execution directly or just an ID
    exec_id = None
    if isinstance(exec_resp, dict):
        exec_id = exec_resp.get("id") or exec_resp.get("executionId")

    # If we got an execution ID, poll with backoff until execution finishes
    exec_detail = exec_resp
    if exec_id:
        for attempt in range(5):
            await asyncio.sleep(0.5 * (attempt + 1))
            exec_detail = await client.get(f"/executions/{exec_id}", includeData=True)
            if isinstance(exec_detail, dict):
                status = exec_detail.get("status", "")
                if status in ("success", "error", "crashed", "canceled"):
                    break

    if isinstance(exec_detail, dict) and "error" in exec_detail:
        return {
            "passed": False,
            "execution_id": exec_id,
            "status": "error",
            "node_results": [],
            "issues": [f"{run_label}: could not fetch execution detail — {exec_detail['error']}"],
            "raw": exec_detail,
        }

    # Parse execution status
    exec_status = "unknown"
    if isinstance(exec_detail, dict):
        exec_status = exec_detail.get("status", exec_detail.get("finished") and "success" or "unknown")

    # Inspect per-node results
    node_results: list[dict[str, Any]] = []
    issues: list[str] = []
    run_data = {}
    if isinstance(exec_detail, dict):
        data_block = exec_detail.get("data", {})
        if isinstance(data_block, dict):
            run_data = data_block.get("resultData", {}).get("runData", {})

    for node_name, node_runs in run_data.items():
        if not isinstance(node_runs, list) or not node_runs:
            continue
        last_run = node_runs[-1]
        if not isinstance(last_run, dict):
            continue

        node_status = "success"
        error_msg = None
        exec_time_ms = last_run.get("executionTime", 0)

        if last_run.get("error"):
            node_status = "error"
            err = last_run["error"]
            error_msg = err.get("message", str(err)) if isinstance(err, dict) else str(err)
            issues.append(f"{run_label}: node '{node_name}' failed — {error_msg}")

        output_items = 0
        node_data = last_run.get("data", {})
        if isinstance(node_data, dict):
            main_output = node_data.get("main", [])
            if isinstance(main_output, list):
                for branch in main_output:
                    if isinstance(branch, list):
                        output_items += len(branch)

        node_results.append({
            "node": node_name,
            "status": node_status,
            "output_items": output_items,
            "execution_time_ms": exec_time_ms,
            "error": error_msg,
        })

        if exec_time_ms and exec_time_ms > 30_000:
            issues.append(
                f"{run_label}: node '{node_name}' took {exec_time_ms}ms (>30s) — may be slow"
            )

    overall_passed = exec_status == "success" and all(
        nr["status"] == "success" for nr in node_results
    )

    if exec_status != "success" and not any("failed" in i for i in issues):
        issues.append(f"{run_label}: execution status is '{exec_status}', expected 'success'")

    return {
        "passed": overall_passed,
        "execution_id": exec_id,
        "status": exec_status,
        "node_results": node_results,
        "issues": issues,
        "raw": exec_detail,
    }


def _compare_runs(
    run1: dict[str, Any],
    run2: dict[str, Any],
) -> dict[str, Any]:
    """Compare two execution runs for consistency.

    Returns dict with 'consistent' (bool) and 'differences' (list of strings).
    """
    differences: list[str] = []

    if run1["status"] != run2["status"]:
        differences.append(
            f"Status differs: run-1='{run1['status']}' vs run-2='{run2['status']}'"
        )

    nodes_1 = {nr["node"]: nr for nr in run1.get("node_results", [])}
    nodes_2 = {nr["node"]: nr for nr in run2.get("node_results", [])}

    all_nodes = set(nodes_1.keys()) | set(nodes_2.keys())
    for name in sorted(all_nodes):
        n1 = nodes_1.get(name)
        n2 = nodes_2.get(name)
        if n1 and not n2:
            differences.append(f"Node '{name}' ran in run-1 but not run-2")
        elif n2 and not n1:
            differences.append(f"Node '{name}' ran in run-2 but not run-1")
        elif n1 and n2:
            if n1["status"] != n2["status"]:
                differences.append(
                    f"Node '{name}' status differs: run-1='{n1['status']}' vs run-2='{n2['status']}'"
                )
            if n1["output_items"] != n2["output_items"]:
                differences.append(
                    f"Node '{name}' output count differs: run-1={n1['output_items']} vs run-2={n2['output_items']}"
                )

    return {"consistent": len(differences) == 0, "differences": differences}


# ---------------------------------------------------------------------------
# Main create-and-validate tool
# ---------------------------------------------------------------------------

async def create_and_validate_workflow(
    client: N8NClient,
    name: str,
    nodes: list[dict[str, Any]],
    connections: dict[str, Any],
    settings: dict[str, Any] | None = None,
    test_data: dict[str, Any] | None = None,
) -> str:
    """Create a workflow and automatically run double validation: structural check + two
    execution passes with consistency comparison.

    This tool is designed to ensure every workflow is thoroughly tested before being
    considered ready. It performs six phases:

    1. Create — sends the workflow to n8n
    2. Read-back — fetches the saved workflow and validates structure against what was sent
    3. First execution — runs the workflow with optional test data and inspects per-node results
    4. Second execution — re-runs the same workflow to catch flaky or non-deterministic issues
    5. Consistency check — compares both runs for identical statuses and output shapes
    6. Report — returns a comprehensive validation report with a PASS/FAIL verdict

    Requires write_mode to be enabled.

    Args:
        client: The N8N API client.
        name: Workflow name.
        nodes: List of node objects defining the workflow steps.
        connections: Connection map between nodes.
        settings: Optional workflow settings.
        test_data: Optional dict of test input data for the execution tests.
            Strongly recommended — without test data, execution tests will run
            with empty input which may not exercise the workflow meaningfully.

    Returns:
        JSON object with a full validation report including:
        - workflow_id: The created workflow's ID
        - structural_validation: pass/fail with issues list
        - execution_run_1: per-node results, status, issues
        - execution_run_2: per-node results, status, issues
        - consistency_check: whether both runs produced the same results
        - all_issues: aggregated list of every issue found
        - verdict: 'PASS' if all checks green, 'FAIL' otherwise
    """
    if err := client.require_write():
        return err

    report: dict[str, Any] = {
        "workflow_id": None,
        "workflow_name": name,
        "structural_validation": {"passed": False, "issues": []},
        "execution_run_1": {"passed": False, "issues": []},
        "execution_run_2": {"passed": False, "issues": []},
        "consistency_check": {"consistent": False, "differences": []},
        "all_issues": [],
        "verdict": "FAIL",
    }

    # ── Phase 1: Create ──────────────────────────────────────────────────
    body: dict[str, Any] = {"name": name, "nodes": nodes, "connections": connections}
    if settings:
        body["settings"] = settings
    create_resp = await client.post("/workflows", body=body)

    if isinstance(create_resp, dict) and "error" in create_resp:
        report["all_issues"].append(f"Creation failed: {create_resp['error']}")
        return json.dumps(report, default=str, indent=2)

    workflow_id = create_resp.get("id") if isinstance(create_resp, dict) else None
    if not workflow_id:
        report["all_issues"].append("Creation returned no workflow ID")
        return json.dumps(report, default=str, indent=2)

    report["workflow_id"] = workflow_id

    # ── Phase 2: Structural validation (read-back) ───────────────────────
    read_back = await client.get(f"/workflows/{workflow_id}")
    struct = _validate_structure(nodes, connections, read_back)
    report["structural_validation"] = struct
    report["all_issues"].extend(struct["issues"])

    # ── Phase 3: First execution test ────────────────────────────────────
    run1 = await _run_and_inspect(client, workflow_id, test_data, "run-1")
    report["execution_run_1"] = {
        "passed": run1["passed"],
        "execution_id": run1["execution_id"],
        "status": run1["status"],
        "node_results": run1["node_results"],
        "issues": run1["issues"],
    }
    report["all_issues"].extend(run1["issues"])

    # ── Phase 4: Second execution test (double-test) ─────────────────────
    run2 = await _run_and_inspect(client, workflow_id, test_data, "run-2")
    report["execution_run_2"] = {
        "passed": run2["passed"],
        "execution_id": run2["execution_id"],
        "status": run2["status"],
        "node_results": run2["node_results"],
        "issues": run2["issues"],
    }
    report["all_issues"].extend(run2["issues"])

    # ── Phase 5: Consistency check ───────────────────────────────────────
    consistency = _compare_runs(run1, run2)
    report["consistency_check"] = consistency
    if not consistency["consistent"]:
        report["all_issues"].extend(
            [f"Consistency: {d}" for d in consistency["differences"]]
        )

    # ── Phase 6: Verdict ─────────────────────────────────────────────────
    all_green = (
        struct["passed"]
        and run1["passed"]
        and run2["passed"]
        and consistency["consistent"]
    )
    report["verdict"] = "PASS" if all_green else "FAIL"

    return json.dumps(report, default=str, indent=2)
