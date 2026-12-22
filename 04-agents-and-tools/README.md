# 04 — Agents and tools

Let a model act through tools, keep it inside limits you set, and build the LeLe Shop assistant.

## Levels

The lessons are not written yet. This outline lists what each level will contain
([ADR-0011](https://github.com/lele4all/lele-playground/blob/main/docs/adr/0011-repository-creation-and-work-in-progress-limit.md)).

| Level | You will be able to |
| --- | --- |
| 00 — Prerequisites | Confirm that your local model can request a tool |
| 01 — Beginner | Write an agent loop by hand, with clear tools and hard limits |
| 02 — Intermediate | Serve and use tools over the Model Context Protocol (MCP), resist prompt injection, and ask a person before acting |
| Interview preparation | Explain how you would limit and review what an agent does |

Level `03-advanced` (agent frameworks compared, remote MCP servers with authorization) is planned after the first milestone.

## Planned lessons

### 00 — Prerequisites

1. Tool call check.

### 01 — Beginner

1. The agent loop, by hand.
2. Designing tools, and the errors they return.
3. Limits on steps, time, and cost.

### 02 — Intermediate

1. A local MCP server.
2. An MCP client.
3. Prompt injection and least privilege.
4. Human approval before an action.

Challenge: add a tool to an agent, then prove that a hostile document cannot make the agent misuse it.

Guided project: the LeLe Shop assistant ([ADR-0004](../docs/adr/0004-guided-project-shop-assistant.md)).
