from dataclasses import dataclass, field


@dataclass
class Reply:
    text: str
    agent: str
    done: bool = True          # False => agent is waiting for more info
    data: dict = field(default_factory=dict)


class BaseAgent:
    name = "base"
    keywords: list = []

    def score(self, message: str) -> int:
        m = message.lower()
        return sum(1 for k in self.keywords if k in m)

    def handle(self, message: str, state: dict) -> Reply:  # pragma: no cover
        raise NotImplementedError
