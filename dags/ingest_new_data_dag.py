import os, glob, sqlite3, csv
from datetime import datetime
from airflow import DAG
from airflow.operators.python import PythonOperator

DB_PATH = os.getenv("DB_PATH", "/opt/airflow/storage/support_queries.db")
NEW_DIR = os.getenv("NEW_DATA_DIR", "/opt/airflow/data/new")

def ensure_schema():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("""        CREATE TABLE IF NOT EXISTS raw_tweets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT,
            username TEXT,
            brand TEXT,
            created_at TEXT
        )
    """)
    cur.execute("""        CREATE TABLE IF NOT EXISTS labeled_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT,
            label TEXT,
            created_at TEXT
        )
    """)
    con.commit()
    con.close()

def ingest_new():
    ensure_schema()
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    files = glob.glob(os.path.join(NEW_DIR, "*.csv"))
    for fp in files:
        with open(fp, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                text = row.get("text")
                label = row.get("label")
                username = row.get("username", "user")
                brand = row.get("brand", "brand")
                now = datetime.utcnow().isoformat()

                cur.execute("INSERT INTO raw_tweets(text, username, brand, created_at) VALUES (?, ?, ?, ?)",
                            (text, username, brand, now))

                if label and label.strip():
                    cur.execute("INSERT INTO labeled_feedback(text, label, created_at) VALUES (?, ?, ?)",
                                (text, label, now))
        os.remove(fp)
    con.commit()
    con.close()

default_args = {"owner": "you", "retries": 0}
with DAG(
    dag_id="ingest_new_data",
    start_date=datetime(2025, 1, 1),
    schedule_interval="@hourly",
    catchup=False,
    default_args=default_args,
) as dag:

    t_ingest = PythonOperator(
        task_id="ingest_new",
        python_callable=ingest_new
    )
