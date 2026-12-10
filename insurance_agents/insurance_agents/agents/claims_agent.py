import re
from database import get_conn, next_claim_id
from .base import BaseAgent, Reply

CLAIM_RE = re.compile(r"CLM\d{4}", re.I)
POLICY_RE = re.compile(r"POL\d{4}", re.I)


class ClaimsAgent(BaseAgent):
    name = "Claims Agent"
    keywords = ["claim", "accident", "damage", "hospital", "reimburse", "file a claim", "stolen"]

    def handle(self, message, state):
        flow = state.setdefault("claim_flow", {})

        # 1) Status lookup
        c = CLAIM_RE.search(message)
        if c:
            conn = get_conn()
            row = conn.execute("SELECT * FROM claims WHERE claim_id=?", (c.group(0).upper(),)).fetchone()
            conn.close()
            if not row:
                return Reply("I couldn't find that claim ID.", self.name)
            return Reply(f"Claim {row['claim_id']} on {row['policy_no']}: **{row['status']}**\n"
                         f"Details: {row['description']}", self.name, data=dict(row))

        # 2) File a new claim (slot filling: policy_no -> description)
        p = POLICY_RE.search(message)
        if p:
            flow["policy_no"] = p.group(0).upper()

        if flow.get("awaiting_description") and not p:
            flow["description"] = message.strip()

        if "policy_no" not in flow:
            return Reply("I can help you file a claim. What's your policy number?", self.name, done=False)

        if "description" not in flow:
            flow["awaiting_description"] = True
            return Reply("Thanks. Briefly describe what happened.", self.name, done=False)

        conn = get_conn()
        pol = conn.execute("SELECT status FROM policies WHERE policy_no=?", (flow["policy_no"],)).fetchone()
        if not pol or pol["status"] != "Active":
            conn.close()
            state.pop("claim_flow", None)
            return Reply("That policy was not found or isn't active, so I can't register a claim.", self.name)
        cid = next_claim_id()
        conn.execute("INSERT INTO claims (claim_id, policy_no, description, status) VALUES (?,?,?,?)",
                     (cid, flow["policy_no"], flow["description"], "Submitted"))
        conn.commit()
        conn.close()
        state.pop("claim_flow", None)
        return Reply(f"✅ Claim registered. Your claim ID is **{cid}**. Status: Submitted.\n"
                     "Our team will contact you within 48 hours.", self.name, data={"claim_id": cid})
