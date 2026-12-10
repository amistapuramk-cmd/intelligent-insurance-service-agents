import re
from .base import BaseAgent, Reply

BASE_RATE = {"health": 0.025, "motor": 0.03, "life": 0.006}


def calculate_premium(kind: str, age: int, cover: float) -> float:
    """Simple illustrative pricing model (NOT actuarial)."""
    age_factor = 1 + max(0, age - 25) * 0.02
    return round(cover * BASE_RATE[kind] * age_factor, 2)


class QuoteAgent(BaseAgent):
    name = "Quote Agent"
    keywords = ["quote", "buy", "new policy", "how much", "price", "estimate", "insure"]

    def handle(self, message, state):
        slots = state.setdefault("quote_slots", {})
        m = message.lower()

        for k in BASE_RATE:
            if k in m:
                slots["kind"] = k
        age = re.search(r"\b(\d{2})\s*(?:years|yrs|yo)?\b", m)
        if "kind" in slots and "age" not in slots and age and 18 <= int(age.group(1)) <= 80 and "cover" not in m:
            slots["age"] = int(age.group(1))
        elif (a := re.search(r"age\D{0,5}(\d{2})", m)):
            slots["age"] = int(a.group(1))
        cover = re.search(r"(\d[\d,]*)\s*(lakh|lac|l|k|crore|cr)?\b", m)
        if "age" in slots and "cover" not in slots and cover:
            val = float(cover.group(1).replace(",", ""))
            mult = {"lakh": 1e5, "lac": 1e5, "l": 1e5, "k": 1e3, "crore": 1e7, "cr": 1e7}.get(cover.group(2), 1)
            if val * mult >= 10000:
                slots["cover"] = val * mult

        if "kind" not in slots:
            return Reply("Which insurance would you like a quote for: Health, Motor or Life?", self.name, done=False)
        if "age" not in slots:
            return Reply("What is your age?", self.name, done=False)
        if "cover" not in slots:
            return Reply("What cover amount do you want? (e.g. 5 lakh, 50L, 1 crore)", self.name, done=False)

        prem = calculate_premium(slots["kind"], slots["age"], slots["cover"])
        text = (f"💡 Estimated {slots['kind'].title()} premium for age {slots['age']} with "
                f"₹{slots['cover']:,.0f} cover: **₹{prem:,.0f}/year**.\n"
                "This is an indicative quote; final pricing depends on underwriting.")
        state.pop("quote_slots", None)
        return Reply(text, self.name, data={"premium": prem})
