# Milestone 8: AI Agent Runner and Tool Tracking

## Overview

Implemented the initial AgentGuard agent execution engine,
including task management, tool registration, execution tracking,
retry handling, and persistent step history.

## Architecture

AgentTask
    |
AgentRunner
    |
ToolExecutionEngine
    |
ToolRegistry
    |
Registered Tools

Each tool execution creates an AgentStep.

Agent tasks and execution steps are persisted using SQLite
through SQLAlchemy repositories.

## Implemented Components

### 1. Agent Task
- Unique task ID
- Agent name and task description
- Pending, running, completed and failed states
- Result and error tracking
- Execution step collection

### 2. Tool Registry
- Register tools
- Retrieve registered tools
- List available tools
- Prevent duplicate registration
- Execute registered tools

### 3. Tool Execution Engine
- Execute registered tools
- Capture input and output
- Track execution duration
- Capture exceptions
- Configurable retries
- No retries by default

### 4. Agent Runner
- Execute an explicit sequence of tool calls
- Track each execution step
- Collect tool outputs
- Stop after a tool failure
- Update task status

### 5. Agent Step Tracking
- Unique step ID
- Parent task ID
- Sequential step number
- Tool name and arguments
- Output and error details
- Start and finish timestamps
- Execution duration

### 6. Database Persistence
SQLite tables:
- executions
- agent_tasks
- agent_steps

Repositories:
- ExecutionRepository
- TaskRepository
- StepRepository

### 7. REST API

POST /agent/tasks
GET /agent/tasks/{task_id}
GET /agent/tasks/{task_id}/steps

Existing execution endpoints remain available.

## Demonstration

Example tool plan:

1. add(5, 3) -> 8
2. multiply(4, 2) -> 8

Expected task result:

8
8

## Testing

The milestone currently has 85 automated tests.

Run:

    uv run ruff check .
    uv run pytest -v

## Current Limitations

- Tool plans are supplied explicitly.
- Autonomous LLM-based planning is not implemented yet.
- Agent task execution is synchronous.
- Retry policies are configurable but do not yet include
  exponential backoff or distributed retry coordination.
- Step persistence is implemented; task persistence is
  implemented separately through TaskRepository.

## Future Improvements

- LLM-based tool selection
- Context-aware next-step planning
- Execution tracing
- Metrics and reliability scoring
- Asynchronous task execution
- Dashboard integration
