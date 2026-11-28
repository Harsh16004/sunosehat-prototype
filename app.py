"""SunoSehat — Spoken After-Visit Guide Prototype (Zero-Key Flask Server)."""

import os
from flask import Flask, jsonify, render_template, request

from db import (
    confirm_visit,
    create_visit,
    get_visit,
    increment_replay,
    init_db,
    list_visits,
    log_qa,
    toggle_dose_log,
)
from language_engine import (
    SUPPORTED_LANGUAGES,
    build_spoken_guide,
    parse_doctor_transcript,
)
from qa_engine import answer_patient_question

app = Flask(__name__)

# Initialize SQLite database and seed realistic demo visits on startup
init_db()


def _key_status() -> dict:
    return {
        "zero_key_mode": True,
        "openai_key_set": bool(os.environ.get("OPENAI_API_KEY")),
        "bhashini_key_set": bool(os.environ.get("BHASHINI_API_KEY")),
        "whatsapp_token_set": bool(os.environ.get("WHATSAPP_API_TOKEN")),
    }


@app.route("/")
def index():
    return render_template("index.html", languages=SUPPORTED_LANGUAGES)


@app.route("/api/health", methods=["GET"])
def api_health():
    return jsonify({"status": "ok", "service": "SunoSehat", "keys": _key_status()})


@app.route("/api/visits", methods=["GET"])
def api_list_visits():
    visits = list_visits()
    return jsonify({"visits": visits, "keys": _key_status()})


@app.route("/api/visits", methods=["POST"])
def api_create_visit():
    data = request.get_json(silent=True) or {}
    if not data.get("patient_name"):
        return jsonify({"error": "patient_name is required"}), 400
    if not data.get("consent_given", False):
        return jsonify({"error": "Patient or attendant consent is required before recording."}), 400
    visit = create_visit(data)
    guide = build_spoken_guide(visit, visit["language"])
    return jsonify({"visit": visit, "guide": guide}), 201


@app.route("/api/visits/<visit_id>", methods=["GET"])
def api_get_visit(visit_id: str):
    visit = get_visit(visit_id)
    if not visit:
        return jsonify({"error": "Visit not found"}), 404
    lang = request.args.get("lang") or visit["language"]
    guide = build_spoken_guide(visit, lang)
    return jsonify({"visit": visit, "guide": guide})


@app.route("/api/visits/<visit_id>/confirm", methods=["POST"])
def api_confirm_visit(visit_id: str):
    visit = confirm_visit(visit_id)
    if not visit:
        return jsonify({"error": "Visit not found"}), 404
    guide = build_spoken_guide(visit, visit["language"])
    return jsonify({"visit": visit, "guide": guide})


@app.route("/api/visits/<visit_id>/replay", methods=["POST"])
def api_replay_visit(visit_id: str):
    count = increment_replay(visit_id)
    return jsonify({"visit_id": visit_id, "replay_count": count})


@app.route("/api/visits/<visit_id>/dose", methods=["POST"])
def api_toggle_dose(visit_id: str):
    data = request.get_json(silent=True) or {}
    med_name = data.get("medicine_name", "").strip()
    slot = data.get("slot", "morning").strip().lower()
    if not med_name:
        return jsonify({"error": "medicine_name is required"}), 400
    doses = toggle_dose_log(visit_id, med_name, slot)
    return jsonify({"visit_id": visit_id, "today_doses": doses})


@app.route("/api/visits/<visit_id>/qa", methods=["POST"])
def api_visit_qa(visit_id: str):
    visit = get_visit(visit_id)
    if not visit:
        return jsonify({"error": "Visit not found"}), 404
    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()
    lang = (data.get("language") or visit["language"]).strip().lower()
    if not question:
        return jsonify({"error": "Please ask a question by voice or text."}), 400

    result = answer_patient_question(visit, question, lang)
    log_qa(visit_id, question, result["answer"], lang, result["grounded"])
    tts_lang = SUPPORTED_LANGUAGES.get(lang, SUPPORTED_LANGUAGES["hindi"])["tts_lang"]
    return jsonify(
        {
            "question": question,
            "answer": result["answer"],
            "grounded": result["grounded"],
            "intent": result["intent"],
            "source_field": result["source_field"],
            "tts_lang": tts_lang,
        }
    )


@app.route("/api/parse-transcript", methods=["POST"])
def api_parse_transcript():
    data = request.get_json(silent=True) or {}
    transcript = data.get("transcript", "")
    parsed = parse_doctor_transcript(transcript)
    return jsonify({"parsed": parsed})


@app.route("/api/whatsapp-send", methods=["POST"])
def api_whatsapp_send():
    """Demonstrates graceful handling when an optional third-party API key is not set."""
    if not os.environ.get("WHATSAPP_API_TOKEN"):
        return (
            jsonify(
                {
                    "sent": False,
                    "message": "WHATSAPP_API_TOKEN key not set. Use the Shareable Village Link or WhatsApp Web button instead.",
                }
            ),
            200,
        )
    return jsonify({"sent": True, "message": "Voice note queued via WhatsApp Cloud API."})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "3000"))
    app.run(host="0.0.0.0", port=port, debug=False)
