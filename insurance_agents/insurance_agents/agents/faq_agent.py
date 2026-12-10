from .base import BaseAgent, Reply

FAQS = {
    ("waiting period",): "Health policies usually have a 30-day initial waiting period and 2-4 years for pre-existing conditions.",
    ("cashless",): "Cashless claims work at network hospitals: show your e-card, the hospital sends pre-authorisation to us.",
    ("documents", "required"): "Typical claim documents: claim form, ID proof, policy copy, bills/invoices, and a discharge summary or FIR (if applicable).",
    ("cancel",): "You can cancel within the 15-day free-look period for a refund (minus minor charges). Contact support to proceed.",
    ("grace",): "Premiums have a 30-day grace period after the due date; cover continues during it for most policies.",
    ("contact", "support", "helpline", "human"): "Support: 1800-000-0000 (Mon-Sat, 9am-6pm) or support@example-insurance.com.",
    ("hello", "hi ", "hey", "help"): "Hello! I can check policies, file/track claims, give quotes and answer FAQs. What do you need?",
}


class FAQAgent(BaseAgent):
    name = "FAQ Agent"
    keywords = ["waiting", "cashless", "documents", "cancel", "grace", "contact", "support",
                "helpline", "human", "hello", "hi", "hey", "help"]

    def handle(self, message, state):
        m = message.lower() + " "
        for keys, answer in FAQS.items():
            if any(k in m for k in keys):
                return Reply(answer, self.name)
        return Reply("I'm not sure about that. Contact support at 1800-000-0000.", self.name)
