from flask import Flask, render_template, jsonify
import subprocess
import platform
import re
from collections import deque
from datetime import datetime

app = Flask(__name__)

HOST = "8.8.8.8"
history = deque(maxlen=20)


def check_network():
    system = platform.system().lower()

    if system == "windows":
        command = ["ping", "-n", "1", "-w", "1500", HOST]
    else:
        command = ["ping", "-c", "1", "-W", "2", HOST]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=3
        )
        output = result.stdout + result.stderr

        if result.returncode == 0:
            match = re.search(r"time[=<]\s*([\d.]+)\s*ms", output, re.I)
            if match:
                latency = float(match.group(1))
            elif re.search(r"time<1ms", output, re.I):
                latency = 0.5
            else:
                latency = 1.0

            return {"status": "Online", "latency": round(latency, 2)}

    except (subprocess.TimeoutExpired, OSError):
        pass

    return {"status": "Offline", "latency": None}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/monitor")
def monitor():
    result = check_network()

    history.append({
        "latency": result["latency"],
        "time": datetime.now().strftime("%H:%M:%S")
    })

    successful = [
        item["latency"] for item in history
        if item["latency"] is not None
    ]

    total = len(history)
    lost = total - len(successful)
    packet_loss = (lost / total * 100) if total else 0

    return jsonify({
        "status": result["status"],
        "latency": result["latency"],
        "packet_loss": round(packet_loss, 2),
        "average": round(sum(successful) / len(successful), 2)
                    if successful else None,
        "minimum": round(min(successful), 2) if successful else None,
        "maximum": round(max(successful), 2) if successful else None,
        "history": list(history)
    })


if __name__ == "__main__":
    app.run(debug=True)
