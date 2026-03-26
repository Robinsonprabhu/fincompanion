from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentOutput:
    reply_en: str
    updates: dict[str, Any] = field(default_factory=dict)
    data: dict[str, Any] = field(default_factory=dict)


class RuleBaseAgent:
    """
    Base class for rule-based agents.
    Each agent should implement `run()` and return an AgentOutput.
    """

    key: str = "base"

    def run(self, message: str, language: str, user_id: str, profile: dict | None = None) -> AgentOutput:  # pragma: no cover
        raise NotImplementedError

