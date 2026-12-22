# ICU Scheduling Monitor

A Streamlit web app that simulates CPU scheduling in an ICU patient monitoring system using SimPy and recommends the safest policy for critical alarms.

**Live app (Streamlit Community Cloud — fast server-side Python):**
https://icu-scheduler-imlvbvbxgkpw7zqcdkhwhs.streamlit.app/

**Static browser mirror (GitHub Pages via `stlite` / WebAssembly, slower first load):**
https://mr-arpit7.github.io/icu-scheduler/

## Files
- `app.py` — Streamlit UI with dark hospital-monitor theme and 5 tabs (Overview, Comparison, Timeline, Workload, Robustness)
- `simulation.py` — SimPy scheduling simulation logic
- `index.html` — GitHub Pages wrapper using `@stlite/browser` (loads `app.py` and `simulation.py` in WebAssembly)
- `requirements.txt` — Python dependencies
- `.streamlit/config.toml` — Dark theme colors for Streamlit widgets
- `.nojekyll` — Ensures GitHub Pages serves `.streamlit/config.toml`

## Run Locally
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Policies Compared
- **FCFS** — First Come First Served
- **SJF** — Shortest Job First (non-preemptive)
- **Priority** — Priority scheduling (non-preemptive)
- **Preemptive** — Priority scheduling (preemptive, 1 ms check)
- **Round Robin** — At 3 configurable time quanta (default: 50, 100, 300 ms)

Alarm deadline defaults to **1000 ms**, measured as alarm response time (first start minus arrival).
