# Network Latency & Packet Loss Analyzer

<badge>Live Demo</badge>

**Live Website:** https://website-uptime-and-performance-monitor-6ljr.onrender.com

A real-time network monitoring dashboard built using Python, Flask, JavaScript, and SQLite.

## Features
- Real-time network latency monitoring
- Packet loss measurement
- Latency statistics
- Historical monitoring data
- Interactive charts
- CSV export

## Technologies
Python | Flask | JavaScript | SQLite | Chart.js | Render
# Network Latency & Packet Loss Analyzer

A Flask-based network monitoring dashboard that measures network response time, records probe outcomes, calculates recent probe-loss percentage, and displays performance history.

## Features
- Live network checks every 5 seconds while the dashboard is open.
- ICMP ping where available, with TCP connection fallback for cloud environments.
- Current latency, average, minimum and maximum latency.
- Recent failed-probe percentage.
- SQLite history (up to 100 recent checks).
- CSV export.
- JSON monitoring and health endpoints.
- Responsive dashboard with Chart.js.

## Run locally (Windows PowerShell)

```powershell
cd network-monitor-latency-packet-loss-analyzer
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## Deploy to Render
1. Push this project folder to a GitHub repository.
2. In Render, create **New + → Web Service** and connect the repository.
3. Set the Root Directory to the folder containing `app.py` (leave blank if `app.py` is at repository root).
4. Build command: `pip install -r requirements.txt`
5. Start command: `gunicorn --workers 1 --threads 4 --timeout 60 app:app`
6. Optional environment variables:
   - `MONITOR_HOST=1.1.1.1`
   - `MONITOR_PORT=443`
   - `CHECK_TIMEOUT=2.5`
   - `HISTORY_LIMIT=100`

A `render.yaml` file is included as a deployment reference.

## API endpoints
- `/health` — service health.
- `/api/monitor` — runs a new probe, stores it, and returns current metrics plus history.
- `/api/history` — returns stored history.
- `/api/export.csv` — downloads recent records as CSV.

## Measurement note
When ICMP is available, the dashboard uses ping and the failed-probe percentage is an estimate of ICMP packet loss over the retained sample window. If ICMP is unavailable, it falls back to TCP connection timing; in that mode the percentage is a TCP connection failure rate, not true IP packet loss. TCP latency measures connection establishment time, not round-trip ICMP latency.

The SQLite database is stored in `instance/monitor.db`. On hosting platforms with ephemeral filesystems, data may be lost when an instance is replaced or redeployed unless persistent storage is configured.
=======
# Website-Uptime-and-Performance-Monitor
The Website Uptime and Performance Monitor is a web-based application designed to continuously monitor website availability, response time, and overall performance. It automatically checks whether a website is online or offline and measures how quickly it responds to user requests. The system provides real-time monitoring, uptime statistics, 
>>>>>>> 9f7461a4766a9898c544b393e8dde67d15921c3c
