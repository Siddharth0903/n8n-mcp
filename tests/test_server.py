"""Tests for the MCP server assembly."""

from __future__ import annotations


def test_server_imports():
    """Server module imports without errors."""
    from n8n_mcp.server import mcp
    assert mcp.name == "n8n-mcp"


def test_main_exists():
    """Entry point function exists."""
    from n8n_mcp.server import main
    assert callable(main)


def test_create_and_validate_workflow_registered():
    """The create_and_validate_workflow tool is registered on the server."""
    from n8n_mcp.server import create_and_validate_workflow
    assert callable(create_and_validate_workflow)


def test_prompts_loaded():
    """All 8 prompt templates are defined."""
    from n8n_mcp.prompts.templates import PROMPTS
    assert len(PROMPTS) == 8
    expected = {"debug_workflow", "workflow_health_check", "execution_report",
                "find_workflow", "data_audit", "security_review",
                "create_and_test_workflow", "validate_workflow"}
    assert set(PROMPTS.keys()) == expected


def test_prompt_templates_format():
    """Prompt templates with arguments can be formatted."""
    from n8n_mcp.prompts.templates import PROMPTS
    result = PROMPTS["debug_workflow"]["template"].format(workflow_id="wf-123")
    assert "wf-123" in result


def test_prompt_templates_no_args():
    """Prompt templates without arguments are plain strings."""
    from n8n_mcp.prompts.templates import PROMPTS
    result = PROMPTS["workflow_health_check"]["template"]
    assert "list_workflows" in result
