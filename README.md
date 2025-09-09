Funnel Data Assignment – Your Name
📂 Project Structure
/sql
  funnel.sql
  intent_distribution.sql
  cancellation_sla.sql
/src
  evo_report.py
/out
  report.json
  funnel.png
  intents.png
INSIGHTS.md
README.md

🚀 Setup Instructions
1. Clone or Download
git clone https://github.com/your-username/funnel-data-assignment.git
cd funnel-data-assignment


Or download the folder as a ZIP and extract it.

2. Environment Setup
Python (recommended):

Python 3.9+ required

Install dependencies:

pip install pandas matplotlib


(sqlite3 is built-in with Python, no extra install needed)

3. Running SQL Queries

Open DB Browser for SQLite or your SQL client.

Load the provided CSVs into tables (events, messages, orders).

Execute each query file separately:

sql/funnel.sql

sql/intent_distribution.sql

sql/cancellation_sla.sql

Each file will produce the required outputs.

4. Running Python Script

From the /src folder (or project root):

python evo_report.py --events ../data/events.csv --messages ../data/messages.csv --orders ../data/orders.csv --out ../out/


If you don’t pass arguments, the script will use default paths defined inside.

This will:

Generate report.json in /out

Save two charts:

funnel.png

intents.png

📝 Notes & Assumptions

All timestamps are UTC (YYYY-MM-DD HH:MM:SS).

Missing or empty detected_intent → treated as "unknown".

SLA violation = canceled_at - created_at > 60 minutes.

Funnel = Loaded → Interact → Clicks → Purchase.

✅ Deliverables Checklist

 SQL queries in /sql

 Python script in /src/evo_report.py

 Outputs in /out

 Insights in INSIGHTS.md

 README.md