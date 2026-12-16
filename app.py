from flask import Flask, request, jsonify, render_template
from datetime import datetime
import json
import os

app = Flask(__name__)

HISTORY_FILE = "medical_history.json"
PATIENT_FILE = "patient_info.json"
PATIENT_LIST_FILE = "patient_records.json"

DEFAULT_PATIENT = {
    "name": "Ramesh Sharma",
    "age": "68 Years",
    "condition": "Blood Pressure & Diabetes",
    "morning_time": "08:00",
    "afternoon_time": "13:00",
    "night_time": "20:00"
}

current_status = "System Ready — Waiting for Scheduled Dose (8AM / 1PM / 8PM)"


def load_json(filepath, default):
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return default
    return default


def save_json(filepath, data):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


@app.route("/")
def index():
    patient = load_json(PATIENT_FILE, DEFAULT_PATIENT)
    saved_patients = load_json(PATIENT_LIST_FILE, [])
    return render_template(
        "index.html",
        patient=patient,
        saved_patients=saved_patients,
        status=current_status
    )


@app.route("/api/dose", methods=["POST"])
@app.route("/api/add", methods=["POST"])
def receive_dose():
    global current_status
    active_patient = load_json(PATIENT_FILE, DEFAULT_PATIENT)
    data = request.get_json(silent=True) or {}

    slot = data.get("patient_slot") or data.get("slot") or "Morning"
    status = str(data.get("status", "TAKEN")).upper()
    timestamp = data.get("timestamp")
    if not timestamp or timestamp == "Time Unavailable":
        timestamp = datetime.now().strftime("%d-%b-%Y %I:%M:%S %p")

    method = data.get("method")
    if not method:
        method = "Hardware (Button / IR)" if status == "TAKEN" else "Timeout (30s Window)"

    new_entry = {
        "timestamp": timestamp,
        "patient_name": active_patient.get("name", "Patient"),
        "slot": slot,
        "status": status,
        "method": method
    }

    records = load_json(HISTORY_FILE, [])
    records.insert(0, new_entry)
    save_json(HISTORY_FILE, records)

    current_status = f"Last Event: {slot} Dose — {status} ({method})"
    print(f"[ESP32 SYNC] {timestamp} | {new_entry['patient_name']} | {slot} | {status}")
    return jsonify({"message": "Dose logged", "entry": new_entry}), 200


@app.route("/api/patient", methods=["GET", "POST"])
def handle_patient():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        patient_data = {
            "name": data.get("name", "").strip() or "Unnamed Patient",
            "age": data.get("age", "").strip() or "N/A",
            "condition": data.get("condition", "").strip() or "General Care",
            "morning_time": data.get("morning_time", "08:00"),
            "afternoon_time": data.get("afternoon_time", "13:00"),
            "night_time": data.get("night_time", "20:00"),
            "saved_at": datetime.now().strftime("%d-%b-%Y %I:%M %p")
        }
        save_json(PATIENT_FILE, patient_data)

        records = load_json(PATIENT_LIST_FILE, [])
        records.insert(0, patient_data)
        save_json(PATIENT_LIST_FILE, records)

        return jsonify({
            "message": "Patient record saved",
            "patient": patient_data,
            "saved_patients": records
        }), 200

    return jsonify(load_json(PATIENT_FILE, DEFAULT_PATIENT)), 200


@app.route("/api/patient/select", methods=["POST"])
def select_patient():
    data = request.get_json(silent=True) or {}
    idx = data.get("index", 0)
    records = load_json(PATIENT_LIST_FILE, [])
    if 0 <= idx < len(records):
        save_json(PATIENT_FILE, records[idx])
        return jsonify({"patient": records[idx]}), 200
    return jsonify({"error": "Invalid patient index"}), 400


@app.route("/api/patient/clear", methods=["POST"])
def clear_patients():
    save_json(PATIENT_LIST_FILE, [])
    return jsonify({"message": "Patient directory cleared"}), 200


@app.route("/api/logs", methods=["GET"])
def get_logs():
    records = load_json(HISTORY_FILE, [])
    taken_count = sum(1 for r in records if r.get("status") == "TAKEN")
    missed_count = sum(1 for r in records if r.get("status") == "MISSED")
    return jsonify({
        "status": current_status,
        "records": records,
        "stats": {
            "total": len(records),
            "taken": taken_count,
            "missed": missed_count
        }
    })


@app.route("/api/clear", methods=["POST"])
def clear_logs():
    global current_status
    save_json(HISTORY_FILE, [])
    current_status = "Logs Cleared — Waiting for Next Dose"
    return jsonify({"message": "History cleared"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

