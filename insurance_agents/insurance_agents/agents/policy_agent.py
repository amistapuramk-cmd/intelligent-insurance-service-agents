import re
from database import get_conn
from .base import BaseAgent, Reply

POLICY_RE = re.compile(r"POL\d{4}", re.I)


class PolicyAgent(BaseAgent):
    name = "Policy Agent"
    keywords = ["policy", "premium", "renew", "coverage", "due", "lapsed", "status of my policy"]

    def handle(self, message, state):
        m = POLICY_RE.search(message)
        if m:
            state["policy_no"] = m.group(0).upper()
        pno = state.get("policy_no")
        if not pno:
            return Reply("Sure, please share your policy number (e.g. POL1001).", self.name, done=False)

        conn = get_conn()
        row = conn.execute("SELECT * FROM policies WHERE policy_no=?", (pno,)).fetchone()
        conn.close()
        if not row:
            state.pop("policy_no", None)
            return Reply(f"I couldn't find policy {pno}. Please check the number.", self.name, done=False)

        text = (f"Policy {row['policy_no']} ({row['type']}) for {row['holder']}\n"
                f"• Status: {row['status']}\n• Coverage: ₹{row['coverage']:,.0f}\n"
                f"• Premium: ₹{row['premium']:,.0f}\n• Next due date: {row['due_date']}")
        if row["status"] == "Lapsed":
            text += "\n⚠️ Your policy has lapsed. Reply 'renew' or contact support to reinstate it."
        return Reply(text, self.name, data=dict(row))
