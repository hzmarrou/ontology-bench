"""Base agent interface shared by naked and ontology agents."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from ..scoring.scenario_loader import Scenario


@dataclass
class AgentContext:
    """Context provided to an agent — differs between naked and ontology agents."""

    agent_type: str  # "naked" or "ontology"


@dataclass
class AgentResponse:
    """What an agent returns for a scenario."""

    scenario_id: str
    agent_type: str
    metric_selected: str = ""
    tables_used: list[str] = field(default_factory=list)
    relationships_used: list[str] = field(default_factory=list)
    sql_or_gql: str = ""
    answer: str = ""
    ambiguity_flagged: bool = False
    action_policy: str = "execute"
    reasoning: str = ""


class BaseAgent(ABC):
    """Abstract base for benchmark agents."""

    def __init__(self, context: AgentContext):
        self.context = context

    @property
    def agent_type(self) -> str:
        return self.context.agent_type

    @abstractmethod
    def answer(self, scenario: Scenario) -> AgentResponse:
        """Answer a benchmark scenario question."""
        ...
