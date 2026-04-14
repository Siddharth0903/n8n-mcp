# n8n-mcp

The most comprehensive N8N MCP (Model Context Protocol) server — **38 tools** covering the entire N8N API surface. First Python implementation.

## Why n8n-mcp?

Existing N8N MCP servers (all TypeScript) cover 12-20 tools. **n8n-mcp** gives Claude (or any MCP client) **38 tools** across workflows, executions, credentials, tags, variables, data tables, security audits, and more — including features no other implementation covers.

## Competitive Advantage

| Feature | n8n-mcp (Ours) | Best Competitor |
|---|---|---|
| Total tools | **38** | 20 |
| Language | **Python** | TypeScript only |
| Data Tables | **Yes** | No |
| Variables | **Yes** | No |
| Execution annotations | **Yes** | No |
| Workflow versions | **Yes** | No |
| Bulk stop executions | **Yes** | No |
| Security audit | **Yes** | 1 of 5 |
| API discovery | **Yes** | No |

## Features

| Category | Tools |
|---|---|
| **Workflows** | `list_workflows`, `get_workflow`, `create_workflow`, `update_workflow`, `delete_workflow`, `activate_workflow`, `deactivate_workflow`, `get_workflow_version`, `get_workflow_tags`, `update_workflow_tags` |
| **Executions** | `list_executions`, `get_execution`, `delete_execution`, `retry_execution`, `stop_execution`, `stop_many_executions`, `get_execution_tags`, `update_execution_tags` |
| **Credentials** | `list_credentials`, `create_credential`, `update_credential`, `delete_credential`, `get_credential_schema` |
| **Tags** | `list_tags`, `get_tag`, `create_tag`, `update_tag` |
| **Variables** | `list_variables`, `create_variable`, `update_variable` |
| **Data Tables** | `list_data_tables`, `get_data_table`, `create_data_table`, `query_table_rows`, `insert_table_rows` |
| **Admin** | `generate_audit`, `discover_capabilities`, `source_control_pull` |

Plus **6 MCP Prompts** and **6 browsable resources**.

## Quick Start

### 1. Start N8N (Docker)

```bash
docker compose up -d
```

This starts N8N with PostgreSQL at `http://localhost:5678`.

### 2. Get Your API Key

1. Open `http://localhost:5678` in your browser
2. Go to **Settings > n8n API**
3. Create a new API key

### 3. Install n8n-mcp

```bash
git clone <your-repo-url> n8n-mcp
cd n8n-mcp
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

### 4. Configure

```bash
cp .env.example .env
# Edit .env with your API key
```

### 5. Run

```bash
n8n-mcp
```

### Claude Desktop Integration

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "n8n-mcp": {
      "command": "/path/to/your/.venv/bin/n8n-mcp",
      "env": {
        "N8N_MCP_BASE_URL": "http://localhost:5678",
        "N8N_MCP_API_KEY": "your-api-key-here",
        "N8N_MCP_WRITE_MODE": "true"
      }
    }
  }
}
```

## Configuration

| Variable | Default | Description |
|---|---|---|
| `N8N_MCP_BASE_URL` | `http://localhost:5678` | N8N instance URL |
| `N8N_MCP_API_KEY` | — | N8N API key (required) |
| `N8N_MCP_WRITE_MODE` | `false` | Enable create/update/delete operations |
| `N8N_MCP_TIMEOUT` | `30` | HTTP request timeout (seconds) |
| `N8N_MCP_MAX_ITEMS` | `100` | Default pagination limit |
| `N8N_MCP_WEBHOOK_USERNAME` | — | Optional webhook Basic Auth username |
| `N8N_MCP_WEBHOOK_PASSWORD` | — | Optional webhook Basic Auth password |

## MCP Resources

| URI | Description |
|---|---|
| `n8n://workflows` | Browse all workflows |
| `n8n://workflows/{id}` | Browse workflow details |
| `n8n://workflows/{id}/executions` | Browse execution history |
| `n8n://executions/{id}` | Browse execution details |
| `n8n://variables` | Browse instance variables |
| `n8n://data-tables` | Browse data tables |

## MCP Prompts

| Prompt | Description |
|---|---|
| `debug_workflow` | Step-by-step guide to debug a failing workflow |
| `workflow_health_check` | Audit all workflows for health and security |
| `execution_report` | Generate execution analytics for a workflow |
| `find_workflow` | Find a workflow matching a description |
| `data_audit` | Analyze a data table's structure and contents |
| `security_review` | Full security review of the N8N instance |

## Safety

- **Write mode is OFF by default** — only read operations are allowed until you explicitly set `N8N_MCP_WRITE_MODE=true`
- **Credential secrets are never exposed** — the N8N API only returns metadata
- **Structured error responses** — every error returns actionable JSON, not raw exceptions
- **Request timeouts** — prevent hanging connections

## Architecture

```
Claude / AI Assistant
        │
        ▼
   ┌─────────┐
   │ n8n-mcp │  (FastMCP server, Python)
   │         │
   │ 38 tools│
   │ 6 rsrc  │
   │ 6 prompt│
   └────┬────┘
        │ httpx (async)
        ▼
   ┌─────────┐
   │ N8N API │  /api/v1 (REST)
   │         │
   │ 55 endpt│
   └────┬────┘
        │
        ▼
   ┌─────────┐
   │Workflows│
   │  & Data │
   └─────────┘
```

## License

MIT
