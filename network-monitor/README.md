# Network Latency & Packet Loss Analyzer

A beginner-friendly Flask application that checks connectivity to `8.8.8.8`, measures ping latency, estimates packet loss across the latest 20 checks, and displays a live dashboard.

## Requirements
- Python 3.9+
- Internet connection
- VS Code (recommended)

## Run on Windows PowerShell

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser.

If PowerShell blocks environment activation, run this command for the current terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```
Then activate the environment again.

## Notes
- The application sends one ping every two seconds to `8.8.8.8` (Google Public DNS).
- Packet loss is an estimate based on the most recent 20 ping checks.
- The history is kept in memory and resets when the Flask server restarts.
- This is a ping-based connectivity monitor, not a full packet capture or bandwidth analyzer.
- Chart.js is loaded from a CDN, so the chart requires internet access.
