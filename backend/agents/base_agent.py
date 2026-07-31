from abc import ABC, abstractmethod
from schemas.agent_context import AgentContext

class BaseAgent(ABC):

    @abstractmethod
    def run(self, context: AgentContext) -> AgentContext:
        pass