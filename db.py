"""SQLite persistence layer for SunoSehat prototype."""

import json
import os
import sqlite3
import uuid
from datetime import datetime, timedelta


def get_db_path() -> str:
    return os.environ.get("DB_PATH", os.path.join("data", "sunosehat.db"))


def get_connection() -> sqlite3.Connection:
    db_path = get_db_path()
    os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS visits (
            id TEXT PRIMARY KEY,
            patient_name TEXT NOT NULL,
            attendant_name TEXT NOT NULL,
            village TEXT NOT NULL,
            department TEXT NOT NULL,
            doctor_name TEXT NOT NULL,
            language TEXT NOT NULL,
            consent_given INTEGER NOT NULL DEFAULT 1,
            raw_transcript TEXT NOT NULL,
            medicines_json TEXT NOT NULL,
            diet_avoid TEXT NOT NULL,
            diet_allowed TEXT NOT NULL,
            warning_signs TEXT NOT NULL,
            next_visit_date TEXT NOT NULL,
            extra_notes TEXT NOT NULL,
            confirmed INTEGER NOT NULL DEFAULT 0,
            confirmed_at TEXT,
            replay_count INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS dose_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            visit_id TEXT NOT NULL,
            medicine_name TEXT NOT NULL,
            slot TEXT NOT NULL,
            taken_date TEXT NOT NULL,
            taken_at TEXT NOT NULL,
            FOREIGN KEY (visit_id) REFERENCES visits(id)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS qa_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            visit_id TEXT NOT NULL,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            language TEXT NOT NULL,
            grounded INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (visit_id) REFERENCES visits(id)
        )
        """
    )

    conn.commit()
    seed_sample_visits(conn)
    conn.close()


def seed_sample_visits(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) AS cnt FROM visits")
    if cur.fetchone()["cnt"] > 0:
        return

    now = datetime.now()
    next_21 = (now + timedelta(days=21)).strftime("%Y-%m-%d")
    next_30 = (now + timedelta(days=30)).strftime("%Y-%m-%d")

    samples = [
        {
            "id": "SS-TB-101",
            "patient_name": "Ramesh Kumar",
            "attendant_name": "Suresh (Son)",
            "village": "Buxar, Bihar",
            "department": "TB & Pulmonology (DOTS)",
            "doctor_name": "Dr. Anjali Verma",
            "language": "bhojpuri",
            "consent_given": 1,
            "raw_transcript": (
                "Ramesh ji ko 4-FDC TB ki teen goli subah khali pet leni hai, "
                "nashte se aadha ghanta pehle. Pyridoxine ek goli raat ko khane ke baad. "
                "Ghar ka saada khana jaise dal, roti, chawal aur anda kha sakte hain. "
                "Sharab aur tambaku bilkul band. Agar aankh ya peshab peela ho, "
                "ya tez ulti aaye toh turant hospital aana hai. Dawai beech mein band nahi karni hai. "
                "Agli mulaqat 21 din baad."
            ),
            "medicines": [
                {
                    "name": "4-FDC TB Tablet (Rifampicin + Isoniazid)",
                    "dose": "3 tablets",
                    "timing": "Morning before food (empty stomach, 30 min before breakfast)",
                    "slots": ["morning"],
                    "duration": "Continue daily without skipping",
                },
                {
                    "name": "Pyridoxine (Vitamin B6)",
                    "dose": "1 tablet",
                    "timing": "Night after dinner",
                    "slots": ["night"],
                    "duration": "Daily with TB course",
                },
            ],
            "diet_avoid": "Alcohol (sharab), tobacco/gutkha, and skipping doses even if you feel better.",
            "diet_allowed": "Normal home food: roti, rice (chawal), dal, green vegetables, milk, eggs, and plenty of water.",
            "warning_signs": "Yellow eyes (jaundice), continuous vomiting, severe skin rash, or blurred vision.",
            "next_visit_date": next_21,
            "extra_notes": "Urine may turn slightly orange-red because of the TB medicine. This is normal and harmless. Do NOT stop medicine on your own.",
            "confirmed": 1,
            "confirmed_at": now.isoformat(timespec="seconds"),
            "replay_count": 4,
            "created_at": now.isoformat(timespec="seconds"),
        },
        {
            "id": "SS-DM-202",
            "patient_name": "Sunita Devi",
            "attendant_name": "Meena (Daughter)",
            "village": "Cuttack, Odisha",
            "department": "Diabetes & Endocrinology",
            "doctor_name": "Dr. Rajesh Nair",
            "language": "odia",
            "consent_given": 1,
            "raw_transcript": (
                "Sunita ji ko Metformin 500mg subah aur raat khane ke baad leni hai. "
                "Glimepiride 1mg subah nashte se 15 minute pehle. "
                "Meetha, cheeni, mithai aur maida band rakhein. "
                "Roti, dal, hari sabzi aur thoda chawal kha sakti hain. "
                "Agar chakkar aaye, paseena aaye ya haath kaampein toh turant cheeni wala paani piyein. "
                "Agli jaanch 30 din baad khali pet sugar test ke saath."
            ),
            "medicines": [
                {
                    "name": "Metformin 500mg",
                    "dose": "1 tablet twice daily",
                    "timing": "Morning and Night after food",
                    "slots": ["morning", "night"],
                    "duration": "30 days",
                },
                {
                    "name": "Glimepiride 1mg",
                    "dose": "1 tablet once daily",
                    "timing": "Morning 15 minutes before breakfast",
                    "slots": ["morning"],
                    "duration": "30 days",
                },
            ],
            "diet_avoid": "Sugar, sweets (mithai), sugary tea, fried snacks, and skipping meals after taking morning tablet.",
            "diet_allowed": "Roti, dal, green vegetables, salads, and small portion of rice with vegetables.",
            "warning_signs": "Sudden dizziness, heavy sweating, shaking hands (low sugar), or foot wounds that do not heal.",
            "next_visit_date": next_30,
            "extra_notes": "Come fasting (empty stomach) for blood sugar test on the next visit.",
            "confirmed": 1,
            "confirmed_at": now.isoformat(timespec="seconds"),
            "replay_count": 2,
            "created_at": now.isoformat(timespec="seconds"),
        },
    ]

    for s in samples:
        cur.execute(
            """
            INSERT INTO visits (
                id, patient_name, attendant_name, village, department, doctor_name,
                language, consent_given, raw_transcript, medicines_json,
                diet_avoid, diet_allowed, warning_signs, next_visit_date,
                extra_notes, confirmed, confirmed_at, replay_count, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                s["id"],
                s["patient_name"],
                s["attendant_name"],
                s["village"],
                s["department"],
                s["doctor_name"],
                s["language"],
                s["consent_given"],
                s["raw_transcript"],
                json.dumps(s["medicines"], ensure_ascii=False),
                s["diet_avoid"],
                s["diet_allowed"],
                s["warning_signs"],
                s["next_visit_date"],
                s["extra_notes"],
                s["confirmed"],
                s["confirmed_at"],
                s["replay_count"],
                s["created_at"],
            ),
        )
    conn.commit()


def _row_to_visit(row: sqlite3.Row) -> dict:
    d = dict(row)
    d["medicines"] = json.loads(d.pop("medicines_json"))
    d["consent_given"] = bool(d["consent_given"])
    d["confirmed"] = bool(d["confirmed"])
    return d


def list_visits() -> list[dict]:
    conn = get_connection()
    rows = conn.execute("SELECT * FROM visits ORDER BY created_at DESC").fetchall()
    conn.close()
    return [_row_to_visit(r) for r in rows]


def get_visit(visit_id: str) -> dict | None:
    conn = get_connection()
    row = conn.execute("SELECT * FROM visits WHERE id = ?", (visit_id,)).fetchone()
    if not row:
        conn.close()
        return None
    visit = _row_to_visit(row)
    today = datetime.now().strftime("%Y-%m-%d")
    doses = conn.execute(
        "SELECT medicine_name, slot, taken_at FROM dose_logs WHERE visit_id = ? AND taken_date = ?",
        (visit_id, today),
    ).fetchall()
    qa_rows = conn.execute(
        "SELECT question, answer, language, grounded, created_at FROM qa_logs WHERE visit_id = ? ORDER BY id DESC LIMIT 10",
        (visit_id,),
    ).fetchall()
    conn.close()
    visit["today_doses"] = [dict(x) for x in doses]
    visit["recent_qa"] = [dict(x) for x in qa_rows]
    return visit


def create_visit(payload: dict) -> dict:
    visit_id = payload.get("id") or f"SS-{uuid.uuid4().hex[:6].upper()}"
    now = datetime.now().isoformat(timespec="seconds")
    confirmed = 1 if payload.get("confirmed") else 0
    confirmed_at = now if confirmed else None

    conn = get_connection()
    conn.execute(
        """
        INSERT INTO visits (
            id, patient_name, attendant_name, village, department, doctor_name,
            language, consent_given, raw_transcript, medicines_json,
            diet_avoid, diet_allowed, warning_signs, next_visit_date,
            extra_notes, confirmed, confirmed_at, replay_count, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            visit_id,
            payload["patient_name"].strip(),
            payload.get("attendant_name", "Family Attendant").strip(),
            payload.get("village", "Rural District").strip(),
            payload.get("department", "General Medicine").strip(),
            payload.get("doctor_name", "Duty Doctor").strip(),
            payload.get("language", "hindi").strip().lower(),
            1 if payload.get("consent_given", True) else 0,
            payload.get("raw_transcript", "").strip(),
            json.dumps(payload.get("medicines", []), ensure_ascii=False),
            payload.get("diet_avoid", "").strip(),
            payload.get("diet_allowed", "").strip(),
            payload.get("warning_signs", "").strip(),
            payload.get("next_visit_date", "").strip(),
            payload.get("extra_notes", "").strip(),
            confirmed,
            confirmed_at,
            0,
            now,
        ),
    )
    conn.commit()
    conn.close()
    return get_visit(visit_id)


def confirm_visit(visit_id: str) -> dict | None:
    now = datetime.now().isoformat(timespec="seconds")
    conn = get_connection()
    conn.execute(
        "UPDATE visits SET confirmed = 1, confirmed_at = ? WHERE id = ?",
        (now, visit_id),
    )
    conn.commit()
    conn.close()
    return get_visit(visit_id)


def increment_replay(visit_id: str) -> int:
    conn = get_connection()
    conn.execute("UPDATE visits SET replay_count = replay_count + 1 WHERE id = ?", (visit_id,))
    conn.commit()
    row = conn.execute("SELECT replay_count FROM visits WHERE id = ?", (visit_id,)).fetchone()
    conn.close()
    return row["replay_count"] if row else 0


def toggle_dose_log(visit_id: str, medicine_name: str, slot: str) -> list[dict]:
    today = datetime.now().strftime("%Y-%m-%d")
    now = datetime.now().isoformat(timespec="seconds")
    conn = get_connection()
    existing = conn.execute(
        """
        SELECT id FROM dose_logs
        WHERE visit_id = ? AND medicine_name = ? AND slot = ? AND taken_date = ?
        """,
        (visit_id, medicine_name, slot, today),
    ).fetchone()

    if existing:
        conn.execute("DELETE FROM dose_logs WHERE id = ?", (existing["id"],))
    else:
        conn.execute(
            """
            INSERT INTO dose_logs (visit_id, medicine_name, slot, taken_date, taken_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (visit_id, medicine_name, slot, today, now),
        )
    conn.commit()
    doses = conn.execute(
        "SELECT medicine_name, slot, taken_at FROM dose_logs WHERE visit_id = ? AND taken_date = ?",
        (visit_id, today),
    ).fetchall()
    conn.close()
    return [dict(x) for x in doses]


def log_qa(visit_id: str, question: str, answer: str, language: str, grounded: bool) -> None:
    now = datetime.now().isoformat(timespec="seconds")
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO qa_logs (visit_id, question, answer, language, grounded, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (visit_id, question, answer, language, 1 if grounded else 0, now),
    )
    conn.commit()
    conn.close()
