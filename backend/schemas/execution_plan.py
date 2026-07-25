from pydantic import BaseModel
from typing import List


class ExecutionStep(BaseModel):

    name: str

    description: str


class ExecutionPlan(BaseModel):

    steps: List[ExecutionStep]