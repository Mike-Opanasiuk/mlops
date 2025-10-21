import os, csv, sqlite3, argparse
from datetime import datetime

def ensure_schema(con):
    cur = con.cursor()
    cur.execute("""        CREATE TABLE IF NOT EXISTS raw_tweets (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          text TEXT, username TEXT, brand TEXT, created_at TEXT
        )
    """)
    cur.execute("""        CREATE TABLE IF NOT EXISTS labeled_feedback (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          text TEXT, label TEXT, created_at TEXT
        )
    """)
    cur.execute("""        CREATE TABLE IF NOT EXISTS predictions (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          text TEXT, predicted_label TEXT, confidence REAL, created_at TEXT
        )
    """)
    con.commit()

def seed_from_csv(con, csv_path):
    cur = con.cursor()
    now = datetime.utcnow().isoformat()
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    for r in rows:
        text = r["text"].strip()
        label = r.get("label", "").strip()
        cur.execute("INSERT INTO raw_tweets(text, username, brand, created_at) VALUES (?, ?, ?, ?)",
                    (text, r.get("username","user"), r.get("brand","brand"), now))
        if label:
            cur.execute("INSERT INTO labeled_feedback(text, label, created_at) VALUES (?, ?, ?)",
                        (text, label, now))
    con.commit()
    return len(rows)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="storage/support_queries.db")
    parser.add_argument("--csv", default="data/seed/seed_support_queries.csv")
    args = parser.parse_args()

    os.makedirs("storage", exist_ok=True)
    con = sqlite3.connect(args.db)
    ensure_schema(con)
    n = seed_from_csv(con, args.csv)
    con.close()
    print(f"Seeded {n} rows into SQLite at {args.db}")
