"""Optional LLM fallback. Active only if ANTHROPIC_API_KEY is set."""
import json
import os
import urllib.request
from .base import BaseAgent, Reply

SYSTEM = ("You are a helpful insurance service assistant. Answer briefly. "
          "Never invent policy data; for account-specific questions ask for a policy number.")


class LLMFallback(BaseAgent):
    name = "AI Assistant"

    def handle(self, message, state):
        key = os.getenv("ANTHROPIC_API_KEY")
        if not key:
            return Reply("I can help with policies, claims, quotes and FAQs. Could you rephrase your question?", self.name)
        body = json.dumps({
            "model": os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6"),
            "max_tokens": 400, "system": SYSTEM,
            "messages": [{"role": "user", "content": message}],
        }).encode()
        req = urllib.request.Request("https://api.anthropic.com/v1/messages", body, {
            "content-type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                data = json.load(r)
            return Reply(data["content"][0]["text"], self.name)
        except Exception as e:  # network/API errors shouldn't crash the chat
            return Reply(f"AI service unavailable right now ({type(e).__name__}).", self.name)
