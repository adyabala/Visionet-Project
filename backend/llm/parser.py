import json

from schemas.execution_plan import ExecutionPlan


def parse_execution_plan(text: str) -> ExecutionPlan:

    text = text.replace("```json", "")
    text = text.replace("```", "")
    text = text.strip()

    data = json.loads(text)

    return ExecutionPlan(**data)