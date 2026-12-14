import csv
import io
import os
import platform
import re
import socket
import sqlite3
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, render_template, Response

app = Flask(__name__)

# Configure these in your hosting dashboard if you want to monitor another target.
TARGET_HOST = os.getenv("MONITOR_HOST", "1.1.1.1")
TARGET_PORT = int(os.getenv("MONITOR_PORT", "443"))
CHECK_TIMEOUT = float(os.getenv("CHECK_TIMEOUT", "2.5"))
HISTORY_LIMIT = int(os.getenv("HISTORY_LIMIT", "100"))

DATA_DIR = Path(os.getenv("DATA_DIR", "instance"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "monitor.db"


def get_db():
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_db() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS checks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                checked_at TEXT NOT NULL,
                host TEXT NOT NULL,
                latency_ms REAL,
                status TEXT NOT NULL,
                method TEXT NOT NULL
            )
        """)
        connection.commit()


def icmp_probe(host):
    """Try one ICMP ping. Some cloud hosts disable ICMP; TCP is used as fallback."""
    system = platform.system().lower()
    if system == "windows":
        command = ["ping", "-n", "1", "-w", str(int(CHECK_TIMEOUT * 1000)), host]
    else:
        command = ["ping", "-c", "1", "-W", str(max(1, int(CHECK_TIMEOUT))), host]

    try:
        result = subprocess.run(
            command, capture_output=True, text=True,
            timeout=CHECK_TIMEOUT + 1
        )
        output = result.stdout + result.stderr
        if result.returncode == 0:
            match = re.search(r"time[=<]\s*([\d.]+)\s*ms", output, re.I)
            latency = float(match.group(1)) if match else 1.0
            return {"status": "Online", "latency": round(latency, 2), "method": "ICMP"}
    except (subprocess.TimeoutExpired, OSError, FileNotFoundError):
        pass
    return None


def tcp_probe(host, port):
    """Measure TCP connection establishment time as a cloud-friendly fallback."""
    started = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=CHECK_TIMEOUT):
            elapsed = (time.perf_counter() - started) * 1000
        return {"status": "Online", "latency": round(elapsed, 2), "method": "TCP"}
    except (OSError, socket.timeout):
        return {"status": "Offline", "latency": None, "method": "TCP"}


def check_network():
    result = icmp_probe(TARGET_HOST)
    if result is not None:
        return result
    return tcp_probe(TARGET_HOST, TARGET_PORT)


def save_check(result):
    checked_at = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    with get_db() as connection:
        connection.execute(
            "INSERT INTO checks (checked_at, host, latency_ms, status, method) VALUES (?, ?, ?, ?, ?)",
            (checked_at, TARGET_HOST, result["latency"], result["status"], result["method"])
        )
        connection.execute("""
            DELETE FROM checks
            WHERE id NOT IN (
                SELECT id FROM checks ORDER BY id DESC LIMIT ?
            )
        """, (HISTORY_LIMIT,))
        connection.commit()
    return checked_at


def read_history(limit=HISTORY_LIMIT):
    with get_db() as connection:
        rows = connection.execute(
            "SELECT id, checked_at, host, latency_ms, status, method "
            "FROM checks ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(row) for row in reversed(rows)]


@app.route("/")
def home():
    return render_template("index.html", target_host=TARGET_HOST, target_port=TARGET_PORT)


@app.route("/health")
def health():
    return jsonify({"ok": True, "service": "Network Latency & Packet Loss Analyzer"})


@app.route("/api/monitor")
def monitor():
    result = check_network()
    checked_at = save_check(result)
    history = read_history()

    successful = [item["latency_ms"] for item in history if item["latency_ms"] is not None]
    total = len(history)
    failed = total - len(successful)
    failure_rate = (failed / total * 100) if total else 0

    return jsonify({
        "status": result["status"],
        "latency": result["latency"],
        "method": result["method"],
        "host": TARGET_HOST,
        "port": TARGET_PORT,
        "checked_at": checked_at,
        "sample_count": total,
        "packet_loss": round(failure_rate, 2),
        "average": round(sum(successful) / len(successful), 2) if successful else None,
        "minimum": round(min(successful), 2) if successful else None,
        "maximum": round(max(successful), 2) if successful else None,
        "history": history
    })


@app.route("/api/history")
def history_api():
    return jsonify({"history": read_history()})


@app.route("/api/export.csv")
def export_csv():
    records = read_history(HISTORY_LIMIT)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Timestamp", "Host", "Latency (ms)", "Status", "Probe method"])
    for item in records:
        writer.writerow([
            item["checked_at"], item["host"], item["latency_ms"],
            item["status"], item["method"]
        ])
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=network-monitor-history.csv"}
    )


initialize_database()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
