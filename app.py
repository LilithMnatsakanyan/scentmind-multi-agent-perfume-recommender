"""
Flask Web Application — ScentMind
Routes:
  GET  /          → Գլխավոր էջ
  GET  /quiz      → Հարցաշար (հոտերի ընտրություն)
  POST /analyze   → Ընտրությունների ուղարկում → result
  GET  /result    → Արդյունքների էջ
"""

import os
import secrets

from flask import Flask, render_template, request, jsonify, session
from orchestrator import Orchestrator

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)  # session-ի համար

# Orchestrator-ը մեկ անգամ initialize — ML մոդելի loading-ի համար
orchestrator = Orchestrator()


@app.route("/")
def index():
    """Գլխավոր էջ"""
    return render_template("index.html")


@app.route("/quiz")
def quiz():
    """Հարցաշարի էջ — հոտերի ցուցակ"""
    scents = orchestrator.get_quiz_scents()
    return render_template("quiz.html", scents=scents)


@app.route("/analyze", methods=["POST"])
def analyze():
    """
    Ընտրությունների ուղարկում և pipeline գործարկում
    Frontend-ը JSON-ով ուղարկում է:
    { "choices": ["Վարդ", "Lavender", "Ծով"] }
    """
    data = request.get_json()
    choices = data.get("choices", [])

    if len(choices) < 3:
        return jsonify({"error": "Խնդրում ենք ընտրել առնվազն 3 բույր"}), 400

    # Orchestrator pipeline
    result = orchestrator.run(choices)

    # Session-ում պահել
    session["last_result"] = result

    return jsonify({"success": True, "redirect": "/result"})


@app.route("/result")
def result():
    """Արդյունքների էջ"""
    result_data = session.get("last_result")
    if not result_data:
        return render_template("index.html")
    return render_template("result.html", data=result_data)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
