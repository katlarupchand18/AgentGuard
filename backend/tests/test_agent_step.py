from app.agents.step import AgentStep, StepStatus


def create_step():
    return AgentStep(
        task_id="task-123",
        step_number=1,
        tool_name="search",
        input_arguments={"query": "AI agents"},
    )


def test_step_creation():
    step = create_step()

    assert step.task_id == "task-123"
    assert step.step_number == 1
    assert step.tool_name == "search"
    assert step.status == StepStatus.RUNNING
    assert step.finished_at is None


def test_step_has_unique_id():
    first = create_step()
    second = create_step()

    assert first.step_id != second.step_id


def test_step_completion():
    step = create_step()
    step.complete("Search completed")

    assert step.status == StepStatus.COMPLETED
    assert step.output == "Search completed"
    assert step.finished_at is not None


def test_step_failure():
    step = create_step()
    step.fail("Search failed")

    assert step.status == StepStatus.FAILED
    assert step.error == "Search failed"
    assert step.finished_at is not None


def test_step_records_input_arguments():
    step = create_step()

    assert step.input_arguments == {"query": "AI agents"}


def test_step_records_timestamps():
    step = create_step()

    assert step.started_at is not None
    assert step.finished_at is None
