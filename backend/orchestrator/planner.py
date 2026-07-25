from llm.groq_client import generate
from llm.prompts import PLANNER_PROMPT
from llm.parser import parse_execution_plan


class Planner:

    def create_plan(self, request):

        prompt = PLANNER_PROMPT.replace(
            "<<REQUEST>>",
            str(request)
        )

        response = generate(prompt)

        plan = parse_execution_plan(response)

        return plan