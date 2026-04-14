"""MCP Prompt templates for guided AI workflows."""

PROMPTS = {
    "debug_workflow": {
        "name": "debug_workflow",
        "description": "Step-by-step guide to debug a failing workflow",
        "arguments": [
            {"name": "workflow_id", "description": "The workflow ID to debug", "required": True}
        ],
        "template": (
            "Debug workflow '{workflow_id}' step by step:\n\n"
            "1. Use get_workflow to understand the workflow structure and nodes\n"
            "2. Use list_executions with status='error' and workflow_id='{workflow_id}' to find recent failures\n"
            "3. Use get_execution with include_data=true on the most recent failure to see per-node inputs and outputs\n"
            "4. Identify which node failed and examine its input data\n"
            "5. Check if the error is a configuration issue, data issue, or credential issue\n"
            "6. Suggest a specific fix based on the error details"
        ),
    },
    "workflow_health_check": {
        "name": "workflow_health_check",
        "description": "Audit all workflows for health issues and security risks",
        "arguments": [],
        "template": (
            "Run a comprehensive workflow health check:\n\n"
            "1. Use list_workflows to get all workflows\n"
            "2. Identify inactive workflows that might need cleanup\n"
            "3. For active workflows, use list_executions with status='error' to check recent failure rates\n"
            "4. Use generate_audit to run a security audit\n"
            "5. Check for workflows with high failure rates\n"
            "6. Present a dashboard-style summary with:\n"
            "   - Total workflows (active vs inactive)\n"
            "   - Error rates per workflow\n"
            "   - Security findings\n"
            "   - Recommendations for cleanup or fixes"
        ),
    },
    "execution_report": {
        "name": "execution_report",
        "description": "Generate execution analytics for a specific workflow",
        "arguments": [
            {"name": "workflow_id", "description": "The workflow ID to analyze", "required": True}
        ],
        "template": (
            "Generate an execution report for workflow '{workflow_id}':\n\n"
            "1. Use get_workflow to get the workflow name and structure\n"
            "2. Use list_executions for workflow '{workflow_id}' with different status filters:\n"
            "   - status='success' to count successes\n"
            "   - status='error' to count failures\n"
            "   - status='running' to check current state\n"
            "3. Calculate success/failure rates\n"
            "4. Identify common error patterns across failed executions\n"
            "5. Present a summary with:\n"
            "   - Total executions by status\n"
            "   - Success rate percentage\n"
            "   - Most common errors\n"
            "   - Recommendations for improving reliability"
        ),
    },
    "find_workflow": {
        "name": "find_workflow",
        "description": "Find a workflow matching a natural language description",
        "arguments": [
            {"name": "description", "description": "Natural language description of what you're looking for", "required": True}
        ],
        "template": (
            "Find a workflow matching: '{description}'\n\n"
            "1. Use list_workflows to get all workflows\n"
            "2. Use list_tags to understand the tag organization\n"
            "3. Match workflows by name, tags, and node types to the description\n"
            "4. For the best matches, use get_workflow to examine their structure\n"
            "5. Present the top matches with:\n"
            "   - Workflow name and ID\n"
            "   - Why it matches the description\n"
            "   - Whether it's active or inactive\n"
            "   - Key nodes/integrations it uses"
        ),
    },
    "data_audit": {
        "name": "data_audit",
        "description": "Analyze a data table's structure and contents",
        "arguments": [
            {"name": "table_id", "description": "The data table ID to audit", "required": True}
        ],
        "template": (
            "Audit data table '{table_id}':\n\n"
            "1. Use get_data_table to examine the table schema and columns\n"
            "2. Use query_table_rows to sample the data\n"
            "3. Analyze:\n"
            "   - Column types and naming conventions\n"
            "   - Row count and data distribution\n"
            "   - Missing or null values\n"
            "   - Data quality issues\n"
            "4. Present findings with recommendations for:\n"
            "   - Schema improvements\n"
            "   - Data cleanup needs\n"
            "   - Potential indexing or filtering strategies"
        ),
    },
    "security_review": {
        "name": "security_review",
        "description": "Run a full security review of the N8N instance",
        "arguments": [],
        "template": (
            "Run a comprehensive security review:\n\n"
            "1. Use generate_audit to get the full security audit report\n"
            "2. Use list_credentials to check for unused or suspicious credentials\n"
            "3. Use list_workflows to find workflows with:\n"
            "   - Webhook triggers (check if they have authentication)\n"
            "   - Community nodes (potential security risk)\n"
            "   - SQL or database nodes (check for injection risks)\n"
            "4. Use discover_capabilities to verify API key scope is appropriately limited\n"
            "5. Present a prioritized security report with:\n"
            "   - Critical findings (immediate action needed)\n"
            "   - Warnings (should address soon)\n"
            "   - Informational (best practices)\n"
            "   - Specific remediation steps for each finding"
        ),
    },
    "create_and_test_workflow": {
        "name": "create_and_test_workflow",
        "description": "Create a new workflow with thorough testing and end-to-end validation before client delivery",
        "arguments": [
            {
                "name": "description",
                "description": "What the workflow should do — be as detailed as possible",
                "required": True,
            },
            {
                "name": "test_data",
                "description": "Sample JSON data to test the workflow with (optional but strongly recommended)",
                "required": False,
            },
        ],
        "template": (
            "Create, test, and validate a workflow: '{description}'\n"
            "Test data: {test_data}\n\n"
            "Follow ALL phases below. Do NOT skip any phase. Do NOT mark as ready until every check passes.\n\n"
            "=== PHASE 1: REQUIREMENTS & DESIGN ===\n"
            "1. Break down the requirements into discrete workflow steps\n"
            "2. Identify every n8n node needed — triggers, actions, logic (IF, Switch, Merge), "
            "and transformation (Set, Code, Item Lists) nodes\n"
            "3. Plan the data flow between nodes — document what each node receives as input "
            "and what it produces as output\n"
            "4. Use list_credentials to verify all required credentials exist before building\n"
            "5. Design error handling:\n"
            "   - Add Error Trigger node for workflow-level failure notifications\n"
            "   - Plan try/catch (continueOnFail) for nodes that may intermittently fail "
            "(HTTP, API calls, external services)\n"
            "   - Plan fallback paths for critical decision nodes\n"
            "6. Present the design plan and get confirmation before proceeding\n\n"
            "=== PHASE 2: BUILD ===\n"
            "7. Use create_workflow to build the workflow with all planned nodes and connections\n"
            "8. Every node MUST have:\n"
            "   - A descriptive, unique name (never 'Node 1', 'HTTP Request', etc.)\n"
            "   - All required parameters fully populated (no empty fields)\n"
            "   - Proper credential references where needed\n"
            "   - continueOnFail=true on nodes calling external services\n"
            "   - Notes/descriptions on complex logic nodes explaining what they do\n"
            "9. Connection rules:\n"
            "   - Every non-trigger node must have at least one incoming connection\n"
            "   - Every non-terminal node must have at least one outgoing connection\n"
            "   - IF/Switch nodes must have ALL branches connected (true AND false)\n"
            "   - No orphaned nodes allowed\n\n"
            "=== PHASE 3: STRUCTURAL VALIDATION (read-back check) ===\n"
            "10. Use get_workflow on the newly created workflow to read it back from n8n\n"
            "11. Verify the following against your original design:\n"
            "    a. Node count matches — every planned node exists\n"
            "    b. All connections are present — trace every path from trigger to end\n"
            "    c. Trigger node is correct type and properly configured\n"
            "    d. Credential references on each node match existing credentials (cross-reference "
            "with list_credentials output from step 4)\n"
            "    e. No circular connections that could cause infinite loops\n"
            "    f. Workflow settings are appropriate (timeout configured, error workflow set if needed)\n"
            "12. If ANY structural issue is found, use update_workflow to fix it and re-validate\n\n"
            "=== PHASE 4: END-TO-END EXECUTION TEST ===\n"
            "13. Choose the right test method based on trigger type:\n"
            "    - Webhook trigger: use activate_workflow first, then trigger_webhook_test "
            "with the test data\n"
            "    - Manual/other trigger: use execute_workflow with the test data\n"
            "    - Schedule trigger: temporarily switch to manual trigger for testing, "
            "test, then switch back\n"
            "14. Wait for execution to complete, then use list_executions with the workflow_id "
            "to find the test execution\n"
            "15. Use get_execution with include_data=true on the test execution\n"
            "16. For EVERY node in the execution, verify:\n"
            "    a. Status is 'success' (not error, not skipped unexpectedly)\n"
            "    b. Output data shape matches what downstream nodes expect\n"
            "    c. Data transformations produced correct results\n"
            "    d. No warning messages in node output metadata\n"
            "    e. Execution time per node is reasonable (flag anything over 30s)\n"
            "17. If ANY node fails or produces unexpected output:\n"
            "    - Document the exact error and node\n"
            "    - Fix via update_workflow\n"
            "    - Re-run the ENTIRE test (not just the fixed node)\n\n"
            "=== PHASE 5: EDGE CASE & RESILIENCE TESTING ===\n"
            "18. Test with edge cases (run each as a separate execution):\n"
            "    a. Empty/missing optional fields in the input data\n"
            "    b. Null values where data is expected\n"
            "    c. Very large values (long strings, big numbers)\n"
            "    d. Special characters (unicode, HTML entities, SQL-like strings)\n"
            "    e. If applicable: empty arrays, nested objects, duplicate entries\n"
            "19. For each edge case, verify the workflow either:\n"
            "    - Processes it correctly, OR\n"
            "    - Fails gracefully with a clear error (not a crash or hang)\n"
            "20. Test the error handling path:\n"
            "    - Intentionally send malformed data to trigger the error branch\n"
            "    - Verify the Error Trigger node fires correctly\n"
            "    - Confirm error notifications/logs capture useful debugging info\n\n"
            "=== PHASE 6: DELIVERY CHECKLIST & REPORT ===\n"
            "21. Present the final validation report as a checklist:\n\n"
            "    WORKFLOW: [name] (ID: [id])\n"
            "    ─────────────────────────────────────\n"
            "    STRUCTURE\n"
            "      [ ] All nodes present and configured\n"
            "      [ ] All connections verified (no orphans)\n"
            "      [ ] Trigger node correct\n"
            "      [ ] Credentials validated\n"
            "      [ ] Error handling in place\n\n"
            "    EXECUTION TEST\n"
            "      [ ] Test execution completed successfully\n"
            "      [ ] All nodes passed (0 errors)\n"
            "      [ ] Output data matches expectations\n"
            "      [ ] Execution time acceptable\n\n"
            "    EDGE CASES\n"
            "      [ ] Empty input handled\n"
            "      [ ] Null values handled\n"
            "      [ ] Large payloads handled\n"
            "      [ ] Special characters handled\n"
            "      [ ] Error path tested\n\n"
            "    VERDICT: READY FOR DELIVERY / NEEDS FIXES\n"
            "    ─────────────────────────────────────\n\n"
            "22. If all checks pass:\n"
            "    - Use create_tag to ensure 'tested' and 'validated' tags exist\n"
            "    - Use update_workflow_tags to tag the workflow\n"
            "    - Deactivate the workflow if it was only activated for testing\n"
            "    - Report: READY FOR DELIVERY with the workflow ID and a summary\n"
            "23. If any check fails:\n"
            "    - List every failing check with the specific issue\n"
            "    - Fix each issue using update_workflow\n"
            "    - Return to PHASE 3 and re-validate from scratch\n"
            "    - Do NOT deliver until every single check is green"
        ),
    },
    "validate_workflow": {
        "name": "validate_workflow",
        "description": "Validate an existing workflow's structure, credentials, history, and run a live end-to-end test",
        "arguments": [
            {
                "name": "workflow_id",
                "description": "The workflow ID to validate",
                "required": True,
            },
            {
                "name": "test_data",
                "description": "Sample JSON data to test with (optional but recommended for live test)",
                "required": False,
            },
        ],
        "template": (
            "Validate and test workflow '{workflow_id}' end-to-end.\n"
            "Test data: {test_data}\n\n"
            "=== STEP 1: STRUCTURAL ANALYSIS ===\n"
            "1. Use get_workflow to retrieve the full workflow definition\n"
            "2. Map the workflow:\n"
            "   - List every node: name, type, and position in the flow\n"
            "   - Trace all connections from trigger to terminal nodes\n"
            "   - Identify the trigger type\n"
            "3. Check for structural issues:\n"
            "   - Orphaned nodes (not connected to any path)\n"
            "   - Dead-end nodes (receive input but output goes nowhere and are not terminal)\n"
            "   - IF/Switch nodes with unconnected branches\n"
            "   - Nodes with default/empty/placeholder configurations\n"
            "   - Missing error handling on nodes calling external services\n"
            "   - Potential infinite loops (circular references)\n\n"
            "=== STEP 2: CREDENTIAL VALIDATION ===\n"
            "4. Use list_credentials to get all available credentials\n"
            "5. For each node that requires credentials:\n"
            "   - Verify the credential ID referenced in the node exists\n"
            "   - Verify the credential type matches what the node expects\n"
            "   - Flag any missing or type-mismatched credentials\n\n"
            "=== STEP 3: EXECUTION HISTORY ANALYSIS ===\n"
            "6. Use list_executions with workflow_id='{workflow_id}' to pull recent runs\n"
            "7. Analyze the history:\n"
            "   - Total executions and success rate percentage\n"
            "   - Most common failure nodes\n"
            "   - Error message patterns (group similar errors)\n"
            "   - Time trend — is reliability improving or degrading?\n"
            "8. For the 2-3 most recent failures, use get_execution with include_data=true\n"
            "   to identify root causes and whether they share a common issue\n\n"
            "=== STEP 4: LIVE END-TO-END TEST ===\n"
            "9. If test data was provided ({test_data}), run a live test:\n"
            "   - Webhook workflows: use activate_workflow (if not active) + trigger_webhook_test\n"
            "   - Other workflows: use execute_workflow with the test data\n"
            "10. Use get_execution with include_data=true on the test run\n"
            "11. For every node in the execution:\n"
            "    - Verify it executed successfully\n"
            "    - Check output data format and values are correct\n"
            "    - Flag any nodes that took unusually long (>30s)\n"
            "    - Verify data passed between nodes correctly\n\n"
            "=== STEP 5: VALIDATION REPORT ===\n"
            "12. Present a comprehensive report:\n\n"
            "    WORKFLOW: [name] (ID: {workflow_id})\n"
            "    Status: [active/inactive]\n"
            "    ─────────────────────────────────────\n"
            "    STRUCTURE:          PASS / FAIL (details)\n"
            "    CREDENTIALS:        PASS / FAIL (details)\n"
            "    ERROR HANDLING:     PASS / FAIL (details)\n"
            "    HISTORY (n runs):   nn% success rate\n"
            "    LIVE TEST:          PASS / FAIL / SKIPPED (details)\n"
            "    ─────────────────────────────────────\n"
            "    OVERALL VERDICT:    HEALTHY / NEEDS ATTENTION / CRITICAL\n\n"
            "13. For every failing check, provide:\n"
            "    - What exactly is wrong\n"
            "    - Which node(s) are affected\n"
            "    - Specific fix steps (with tool calls to make the fix)\n"
            "14. If fixes are made, re-run the validation from STEP 1"
        ),
    },
}
