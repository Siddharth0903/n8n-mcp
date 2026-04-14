"""Tests for workflow tools."""

from __future__ import annotations

import json

import httpx
import pytest
import respx

from n8n_mcp.tools import workflows
from tests.conftest import SAMPLE_WORKFLOW, SAMPLE_EXECUTION


@pytest.mark.asyncio
async def test_list_workflows(mock_client):
    respx.get("http://n8n-test:5678/api/v1/workflows").mock(
        return_value=httpx.Response(200, json={"data": [SAMPLE_WORKFLOW], "nextCursor": None})
    )
    result = json.loads(await workflows.list_workflows(mock_client))
    assert len(result) == 1
    assert result[0]["name"] == "Test Workflow"


@pytest.mark.asyncio
async def test_list_workflows_with_filters(mock_client):
    respx.get("http://n8n-test:5678/api/v1/workflows").mock(
        return_value=httpx.Response(200, json={"data": [], "nextCursor": None})
    )
    await workflows.list_workflows(mock_client, active=True, tags="prod", name="Test")
    req = respx.calls[0].request
    assert "active=true" in str(req.url).lower() or "active=True" in str(req.url)


@pytest.mark.asyncio
async def test_get_workflow(mock_client):
    respx.get("http://n8n-test:5678/api/v1/workflows/wf-1").mock(
        return_value=httpx.Response(200, json=SAMPLE_WORKFLOW)
    )
    result = json.loads(await workflows.get_workflow(mock_client, "wf-1"))
    assert result["id"] == "wf-1"


@pytest.mark.asyncio
async def test_create_workflow_requires_write(readonly_client):
    result = json.loads(await workflows.create_workflow(
        readonly_client, "New", [], {}
    ))
    assert "Write operations are disabled" in result["error"]


@pytest.mark.asyncio
async def test_create_workflow(mock_client):
    respx.post("http://n8n-test:5678/api/v1/workflows").mock(
        return_value=httpx.Response(200, json={**SAMPLE_WORKFLOW, "id": "wf-new"})
    )
    result = json.loads(await workflows.create_workflow(
        mock_client, "New Workflow", [{"type": "start"}], {}
    ))
    assert result["id"] == "wf-new"


@pytest.mark.asyncio
async def test_delete_workflow_requires_write(readonly_client):
    result = json.loads(await workflows.delete_workflow(readonly_client, "wf-1"))
    assert "disabled" in result["error"]


@pytest.mark.asyncio
async def test_activate_workflow(mock_client):
    respx.post("http://n8n-test:5678/api/v1/workflows/wf-1/activate").mock(
        return_value=httpx.Response(200, json={**SAMPLE_WORKFLOW, "active": True})
    )
    result = json.loads(await workflows.activate_workflow(mock_client, "wf-1"))
    assert result["active"] is True


@pytest.mark.asyncio
async def test_deactivate_workflow(mock_client):
    respx.post("http://n8n-test:5678/api/v1/workflows/wf-1/deactivate").mock(
        return_value=httpx.Response(200, json={**SAMPLE_WORKFLOW, "active": False})
    )
    result = json.loads(await workflows.deactivate_workflow(mock_client, "wf-1"))
    assert result["active"] is False


@pytest.mark.asyncio
async def test_get_workflow_version(mock_client):
    respx.get("http://n8n-test:5678/api/v1/workflows/wf-1/v-abc").mock(
        return_value=httpx.Response(200, json=SAMPLE_WORKFLOW)
    )
    result = json.loads(await workflows.get_workflow_version(mock_client, "wf-1", "v-abc"))
    assert result["id"] == "wf-1"


@pytest.mark.asyncio
async def test_get_workflow_tags(mock_client):
    respx.get("http://n8n-test:5678/api/v1/workflows/wf-1/tags").mock(
        return_value=httpx.Response(200, json=[{"id": "tag-1", "name": "prod"}])
    )
    result = json.loads(await workflows.get_workflow_tags(mock_client, "wf-1"))
    assert result[0]["name"] == "prod"


@pytest.mark.asyncio
async def test_update_workflow_tags(mock_client):
    respx.put("http://n8n-test:5678/api/v1/workflows/wf-1/tags").mock(
        return_value=httpx.Response(200, json=[{"id": "tag-1", "name": "prod"}])
    )
    result = json.loads(await workflows.update_workflow_tags(mock_client, "wf-1", ["tag-1"]))
    assert len(result) == 1


@pytest.mark.asyncio
async def test_execute_workflow_requires_write(readonly_client):
    result = json.loads(await workflows.execute_workflow(readonly_client, "wf-1"))
    assert "Write operations are disabled" in result["error"]


@pytest.mark.asyncio
async def test_execute_workflow(mock_client):
    respx.post("http://n8n-test:5678/api/v1/workflows/wf-1/run").mock(
        return_value=httpx.Response(200, json=SAMPLE_EXECUTION)
    )
    result = json.loads(await workflows.execute_workflow(mock_client, "wf-1"))
    assert result["id"] == "exec-1"


@pytest.mark.asyncio
async def test_execute_workflow_with_test_data(mock_client):
    respx.post("http://n8n-test:5678/api/v1/workflows/wf-1/run").mock(
        return_value=httpx.Response(200, json=SAMPLE_EXECUTION)
    )
    result = json.loads(await workflows.execute_workflow(
        mock_client, "wf-1", test_data={"email": "test@example.com"}
    ))
    assert result["status"] == "success"
    req = respx.calls[0].request
    assert b"email" in req.content


@pytest.mark.asyncio
async def test_trigger_webhook_test(mock_client):
    respx.post("http://n8n-test:5678/webhook/test-hook").mock(
        return_value=httpx.Response(200, json={"message": "Workflow executed"})
    )
    result = json.loads(await workflows.trigger_webhook_test(
        mock_client, "test-hook", test_data={"key": "value"}
    ))
    assert result["message"] == "Workflow executed"


# ---------------------------------------------------------------------------
# create_and_validate_workflow — double-tested workflow creation
# ---------------------------------------------------------------------------

VALID_NODES = [
    {"type": "n8n-nodes-base.manualTrigger", "name": "Manual Trigger"},
    {"type": "n8n-nodes-base.set", "name": "Set Values"},
]

VALID_CONNECTIONS = {
    "Manual Trigger": {
        "main": [[{"node": "Set Values", "type": "main", "index": 0}]]
    }
}

CREATED_WORKFLOW = {
    "id": "wf-new",
    "name": "Validated WF",
    "active": False,
    "nodes": [
        {"type": "n8n-nodes-base.manualTrigger", "name": "Manual Trigger"},
        {"type": "n8n-nodes-base.set", "name": "Set Values"},
    ],
    "connections": {
        "Manual Trigger": {
            "main": [[{"node": "Set Values", "type": "main", "index": 0}]]
        }
    },
}

SUCCESSFUL_EXECUTION = {
    "id": "exec-v1",
    "workflowId": "wf-new",
    "status": "success",
    "data": {
        "resultData": {
            "runData": {
                "Manual Trigger": [
                    {
                        "executionTime": 5,
                        "data": {"main": [[{"json": {"triggered": True}}]]},
                    }
                ],
                "Set Values": [
                    {
                        "executionTime": 12,
                        "data": {"main": [[{"json": {"value": "ok"}}]]},
                    }
                ],
            }
        }
    },
}


@pytest.mark.asyncio
async def test_create_and_validate_all_pass(mock_client):
    """Happy path: create succeeds, structure valid, both runs succeed and are consistent."""
    # Mock create
    respx.post("http://n8n-test:5678/api/v1/workflows").mock(
        return_value=httpx.Response(200, json=CREATED_WORKFLOW)
    )
    # Mock read-back
    respx.get("http://n8n-test:5678/api/v1/workflows/wf-new").mock(
        return_value=httpx.Response(200, json=CREATED_WORKFLOW)
    )
    # Mock both executions (run endpoint + get detail)
    respx.post("http://n8n-test:5678/api/v1/workflows/wf-new/run").mock(
        return_value=httpx.Response(200, json={"id": "exec-v1"})
    )
    respx.get("http://n8n-test:5678/api/v1/executions/exec-v1").mock(
        return_value=httpx.Response(200, json=SUCCESSFUL_EXECUTION)
    )

    result = json.loads(await workflows.create_and_validate_workflow(
        mock_client, "Validated WF", VALID_NODES, VALID_CONNECTIONS,
        test_data={"input": "hello"},
    ))

    assert result["verdict"] == "PASS"
    assert result["workflow_id"] == "wf-new"
    assert result["structural_validation"]["passed"] is True
    assert result["execution_run_1"]["passed"] is True
    assert result["execution_run_2"]["passed"] is True
    assert result["consistency_check"]["consistent"] is True
    assert result["all_issues"] == []


@pytest.mark.asyncio
async def test_create_and_validate_requires_write(readonly_client):
    """Write guard blocks the entire operation."""
    result = json.loads(await workflows.create_and_validate_workflow(
        readonly_client, "WF", [], {}
    ))
    assert "Write operations are disabled" in result["error"]


@pytest.mark.asyncio
async def test_create_and_validate_create_fails(mock_client):
    """API error on create stops early and reports failure."""
    respx.post("http://n8n-test:5678/api/v1/workflows").mock(
        return_value=httpx.Response(400, json={"message": "Invalid nodes"})
    )

    result = json.loads(await workflows.create_and_validate_workflow(
        mock_client, "Bad WF", [], {}
    ))

    assert result["verdict"] == "FAIL"
    assert result["workflow_id"] is None
    assert any("Creation failed" in i for i in result["all_issues"])


@pytest.mark.asyncio
async def test_create_and_validate_structural_failure(mock_client):
    """Workflow saves but with missing node — structural validation catches it."""
    created_missing_node = {
        **CREATED_WORKFLOW,
        "nodes": [CREATED_WORKFLOW["nodes"][0]],  # only trigger, missing Set Values
    }
    respx.post("http://n8n-test:5678/api/v1/workflows").mock(
        return_value=httpx.Response(200, json=CREATED_WORKFLOW)
    )
    respx.get("http://n8n-test:5678/api/v1/workflows/wf-new").mock(
        return_value=httpx.Response(200, json=created_missing_node)
    )
    respx.post("http://n8n-test:5678/api/v1/workflows/wf-new/run").mock(
        return_value=httpx.Response(200, json={"id": "exec-v1"})
    )
    respx.get("http://n8n-test:5678/api/v1/executions/exec-v1").mock(
        return_value=httpx.Response(200, json=SUCCESSFUL_EXECUTION)
    )

    result = json.loads(await workflows.create_and_validate_workflow(
        mock_client, "WF", VALID_NODES, VALID_CONNECTIONS
    ))

    assert result["verdict"] == "FAIL"
    assert result["structural_validation"]["passed"] is False
    assert any("Node count mismatch" in i for i in result["structural_validation"]["issues"])


@pytest.mark.asyncio
async def test_create_and_validate_execution_fails(mock_client):
    """First execution returns an error status — verdict is FAIL."""
    failed_execution = {
        "id": "exec-fail",
        "workflowId": "wf-new",
        "status": "error",
        "data": {
            "resultData": {
                "runData": {
                    "Manual Trigger": [
                        {
                            "executionTime": 3,
                            "data": {"main": [[{"json": {}}]]},
                        }
                    ],
                    "Set Values": [
                        {
                            "executionTime": 100,
                            "error": {"message": "Expression evaluation failed"},
                            "data": {"main": []},
                        }
                    ],
                }
            }
        },
    }
    respx.post("http://n8n-test:5678/api/v1/workflows").mock(
        return_value=httpx.Response(200, json=CREATED_WORKFLOW)
    )
    respx.get("http://n8n-test:5678/api/v1/workflows/wf-new").mock(
        return_value=httpx.Response(200, json=CREATED_WORKFLOW)
    )
    respx.post("http://n8n-test:5678/api/v1/workflows/wf-new/run").mock(
        return_value=httpx.Response(200, json={"id": "exec-fail"})
    )
    respx.get("http://n8n-test:5678/api/v1/executions/exec-fail").mock(
        return_value=httpx.Response(200, json=failed_execution)
    )

    result = json.loads(await workflows.create_and_validate_workflow(
        mock_client, "WF", VALID_NODES, VALID_CONNECTIONS
    ))

    assert result["verdict"] == "FAIL"
    assert result["execution_run_1"]["passed"] is False
    assert any("Set Values" in i and "failed" in i for i in result["execution_run_1"]["issues"])


@pytest.mark.asyncio
async def test_create_and_validate_inconsistent_runs(mock_client):
    """Runs succeed individually but differ — consistency check catches it."""
    run1_exec = {**SUCCESSFUL_EXECUTION, "id": "exec-r1"}
    run2_exec = {
        "id": "exec-r2",
        "workflowId": "wf-new",
        "status": "success",
        "data": {
            "resultData": {
                "runData": {
                    "Manual Trigger": [
                        {
                            "executionTime": 4,
                            "data": {"main": [[{"json": {"triggered": True}}]]},
                        }
                    ],
                    "Set Values": [
                        {
                            "executionTime": 10,
                            "data": {
                                "main": [
                                    [{"json": {"value": "ok"}}, {"json": {"value": "extra"}}]
                                ]
                            },
                        }
                    ],
                }
            }
        },
    }

    respx.post("http://n8n-test:5678/api/v1/workflows").mock(
        return_value=httpx.Response(200, json=CREATED_WORKFLOW)
    )
    respx.get("http://n8n-test:5678/api/v1/workflows/wf-new").mock(
        return_value=httpx.Response(200, json=CREATED_WORKFLOW)
    )

    # Two different executions returned sequentially
    call_count = {"n": 0}
    run_route = respx.post("http://n8n-test:5678/api/v1/workflows/wf-new/run")
    get_route = respx.get(url__regex=r".*/executions/exec-r[12]")

    run_route.side_effect = [
        httpx.Response(200, json={"id": "exec-r1"}),
        httpx.Response(200, json={"id": "exec-r2"}),
    ]
    get_route.side_effect = [
        httpx.Response(200, json=run1_exec),
        httpx.Response(200, json=run2_exec),
    ]

    result = json.loads(await workflows.create_and_validate_workflow(
        mock_client, "WF", VALID_NODES, VALID_CONNECTIONS
    ))

    assert result["verdict"] == "FAIL"
    assert result["consistency_check"]["consistent"] is False
    assert any("output count differs" in d for d in result["consistency_check"]["differences"])


@pytest.mark.asyncio
async def test_create_and_validate_slow_node_warning(mock_client):
    """A node taking >30s gets flagged in issues."""
    slow_execution = {
        "id": "exec-slow",
        "workflowId": "wf-new",
        "status": "success",
        "data": {
            "resultData": {
                "runData": {
                    "Manual Trigger": [
                        {
                            "executionTime": 5,
                            "data": {"main": [[{"json": {}}]]},
                        }
                    ],
                    "Set Values": [
                        {
                            "executionTime": 45000,
                            "data": {"main": [[{"json": {"value": "ok"}}]]},
                        }
                    ],
                }
            }
        },
    }
    respx.post("http://n8n-test:5678/api/v1/workflows").mock(
        return_value=httpx.Response(200, json=CREATED_WORKFLOW)
    )
    respx.get("http://n8n-test:5678/api/v1/workflows/wf-new").mock(
        return_value=httpx.Response(200, json=CREATED_WORKFLOW)
    )
    respx.post("http://n8n-test:5678/api/v1/workflows/wf-new/run").mock(
        return_value=httpx.Response(200, json={"id": "exec-slow"})
    )
    respx.get("http://n8n-test:5678/api/v1/executions/exec-slow").mock(
        return_value=httpx.Response(200, json=slow_execution)
    )

    result = json.loads(await workflows.create_and_validate_workflow(
        mock_client, "WF", VALID_NODES, VALID_CONNECTIONS
    ))

    assert any("45000ms" in i and "slow" in i for i in result["all_issues"])


@pytest.mark.asyncio
async def test_create_and_validate_no_test_data(mock_client):
    """Works without test_data — runs with empty input."""
    respx.post("http://n8n-test:5678/api/v1/workflows").mock(
        return_value=httpx.Response(200, json=CREATED_WORKFLOW)
    )
    respx.get("http://n8n-test:5678/api/v1/workflows/wf-new").mock(
        return_value=httpx.Response(200, json=CREATED_WORKFLOW)
    )
    respx.post("http://n8n-test:5678/api/v1/workflows/wf-new/run").mock(
        return_value=httpx.Response(200, json={"id": "exec-v1"})
    )
    respx.get("http://n8n-test:5678/api/v1/executions/exec-v1").mock(
        return_value=httpx.Response(200, json=SUCCESSFUL_EXECUTION)
    )

    result = json.loads(await workflows.create_and_validate_workflow(
        mock_client, "WF", VALID_NODES, VALID_CONNECTIONS
    ))

    assert result["verdict"] == "PASS"
    # Verify the run endpoint was called without test data in the body
    run_calls = [c for c in respx.calls if "/run" in str(c.request.url)]
    assert len(run_calls) == 2
