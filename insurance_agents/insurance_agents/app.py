from flask import Flask, jsonify, render_template, request
from database import init_db
from agents.router import Router

app = Flask(__name__)
router = Router()


@app.route("/")
def index():
    return render_template("index.html")


@app.post("/api/chat")
def chat():
    payload = request.get_json(force=True)
    message = (payload.get("message") or "").strip()
    if not message:
        return jsonify(error="Empty message"), 400
    reply = router.handle(payload.get("session_id", "default"), message)
    return jsonify(reply=reply.text, agent=reply.agent)


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
