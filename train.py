import os, json, sqlite3, joblib, mlflow, argparse, time
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, classification_report
from sklearn.feature_extraction.text import TfidfVectorizer

USE_WANDB = os.getenv("USE_WANDB", "0") == "1"
if USE_WANDB:
    import wandb
    WANDB_MODE = os.getenv("WANDB_MODE", "offline")
    wandb.init(project=os.getenv("WANDB_PROJECT", "csq-classifier"), mode=WANDB_MODE)

def read_labeled_sqlite(db_path: str):
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute("""        SELECT text, label FROM labeled_feedback
        WHERE text IS NOT NULL AND label IS NOT NULL
""")
    rows = cur.fetchall()
    con.close()
    texts = [r[0] for r in rows]
    labels = [r[1] for r in rows]
    return texts, labels

def ensure_dirs():
    os.makedirs("models", exist_ok=True)
    os.makedirs("artifacts", exist_ok=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="storage/support_queries.db")
    parser.add_argument("--mlflow_uri", default="file:artifacts/mlruns")
    parser.add_argument("--test_size", type=float, default=0.2)
    parser.add_argument("--random_state", type=int, default=42)
    parser.add_argument("--C", type=float, default=1.0)
    parser.add_argument("--class_weight", default="balanced")
    args = parser.parse_args()

    ensure_dirs()
    mlflow.set_tracking_uri(args.mlflow_uri)
    mlflow.set_experiment("csq_baseline")

    texts, labels = read_labeled_sqlite(args.db)
    if len(texts) < 50:
        raise RuntimeError("Not enough labeled rows (<50). Seed more data first.")

    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=args.test_size, random_state=args.random_state, stratify=labels
    )

    vectorizer = TfidfVectorizer(ngram_range=(1,2), min_df=2, max_features=50000)
    Xtr = vectorizer.fit_transform(X_train)
    Xte = vectorizer.transform(X_test)

    clf = LogisticRegression(C=args.C, class_weight=args.class_weight, max_iter=200, n_jobs=-1)

    with mlflow.start_run(run_name=f"baseline_{int(time.time())}"):
        mlflow.log_param("model", "LogisticRegression")
        mlflow.log_param("tfidf_ngram", "1-2")
        mlflow.log_param("tfidf_min_df", 2)
        mlflow.log_param("tfidf_max_features", 50000)
        mlflow.log_param("C", args.C)
        mlflow.log_param("class_weight", args.class_weight)

        clf.fit(Xtr, y_train)
        y_pred = clf.predict(Xte)
        acc = accuracy_score(y_test, y_pred)
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_test, y_pred, average="weighted", zero_division=0
        )

        mlflow.log_metric("accuracy", acc)
        mlflow.log_metric("precision_w", precision)
        mlflow.log_metric("recall_w", recall)
        mlflow.log_metric("f1_w", f1)

        report = classification_report(y_test, y_pred, output_dict=True, zero_division=0)
        with open("artifacts/classification_report.json", "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        mlflow.log_artifact("artifacts/classification_report.json")

        joblib.dump(clf, "models/csq_model.joblib")
        joblib.dump(vectorizer, "models/vectorizer.joblib")

        label_map = sorted(list(set(labels)))
        with open("models/label_map.json", "w", encoding="utf-8") as f:
            json.dump(label_map, f)

        mlflow.log_artifact("models/csq_model.joblib")
        mlflow.log_artifact("models/vectorizer.joblib")
        mlflow.log_artifact("models/label_map.json")

        if USE_WANDB:
            wandb.log({"accuracy": acc, "precision_w": precision, "recall_w": recall, "f1_w": f1})
            wandb.save("models/csq_model.joblib")
            wandb.save("models/vectorizer.joblib")
            wandb.save("models/label_map.json")

        print(f"Accuracy: {acc:.4f}  F1_w: {f1:.4f}")
        print("Done.")

if __name__ == "__main__":
    main()
