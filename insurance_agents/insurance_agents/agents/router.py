"""Router: picks the best agent per message, keeps multi-step flows sticky."""
import re
from .policy_agent import PolicyAgent
from .claims_agent import ClaimsAgent
from .quote_agent import QuoteAgent
from .faq_agent import FAQAgent
from .llm_fallback import LLMFallback

AGENTS = [ClaimsAgent(), QuoteAgent(), PolicyAgent(), FAQAgent()]
FALLBACK = LLMFallback()


class Router:
    def __init__(self):
        self.sessions = {}

    def handle(self, session_id: str, message: str):
        state = self.sessions.setdefault(session_id, {})

        # continue an in-progress flow first
        active = state.get("active")
        if active:
            agent = next(a for a in AGENTS if a.name == active)
        else:
            if re.search(r"CLM\d{4}", message, re.I):
                agent = AGENTS[0]
            elif re.search(r"POL\d{4}", message, re.I) and ClaimsAgent().score(message) == 0:
                agent = AGENTS[2]
            else:
                scored = sorted(((a.score(message), i, a) for i, a in enumerate(AGENTS)),
                                key=lambda t: (-t[0], t[1]))
                best = scored[0]
                agent = best[2] if best[0] > 0 else FALLBACK

        reply = agent.handle(message, state)
        state["active"] = agent.name if (not reply.done and agent is not FALLBACK) else None
        return reply
