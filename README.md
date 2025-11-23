# GR Cup Lap Insight – Sebring Lap Analyzer 🏁

GR Cup Lap Insight is a lightweight analytics dashboard built for the Toyota GR Cup hackathon.  
It turns raw Sebring telemetry (`sebring_lap_end_time_R1.csv`) into:

- A **leaderboard** of best lap times for each car (vehicle_id)
- A **lap-time trend graph** per car across laps
- Simple metrics like best lap, average lap and number of laps analyzed

The goal is to simulate how a race engineer could consume near real-time data during a race weekend.

---

## Features

- Upload GR Cup telemetry CSV (Sebring, Race 1)
- Automatically computes lap times from timestamp events
- Leaderboard of best laps per `vehicle_id`
- Highlights the fastest car in the session
- Lap-time trend graph for any selected car
- Lap range filter to focus on specific segments of the race

---

## Tech Stack

- Python 3
- [Streamlit](https://streamlit.io/) for the dashboard
- [Pandas](https://pandas.pydata.org/) for data processing
- [Matplotlib](https://matplotlib.org/) for charts

---

## How to Run

```bash
git clone <your-repo-url>
cd GR-Strategy-Lab   # or your repo folder

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
streamlit run app.py