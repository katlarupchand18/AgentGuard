from app.agents.task import AgentTask, TaskStatus


def test_task_creation():
    task = AgentTask(
        agent_name="research_agent",
        task="Research AI observability",
    )

    assert task.agent_name == "research_agent"
    assert task.status == TaskStatus.PENDING
    assert task.result is None
    assert task.error is None


def test_task_has_unique_id():
    task_one = AgentTask("agent_one", "Task one")
    task_two = AgentTask("agent_two", "Task two")

    assert task_one.task_id != task_two.task_id


def test_task_start():
    task = AgentTask("research_agent", "Research AI")

    task.start()

    assert task.status == TaskStatus.RUNNING


def test_task_complete():
    task = AgentTask("research_agent", "Research AI")
    task.start()

    task.complete("Research completed successfully")

    assert task.status == TaskStatus.COMPLETED
    assert task.result == "Research completed successfully"
    assert task.finished_at is not None


def test_task_fail():
    task = AgentTask("research_agent", "Research AI")
    task.start()

    task.fail("Tool execution failed")

    assert task.status == TaskStatus.FAILED
    assert task.error == "Tool execution failed"
    assert task.finished_at is not None
