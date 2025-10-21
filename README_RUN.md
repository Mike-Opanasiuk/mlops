# Customer Support Query Classification — Task 2 (Containerization & Monitoring)

This repo contains a Windows-friendly, fully local setup with MLflow + optional W&B offline tracking,
a FastAPI inference service, Docker containerization, SQLite storage, and an Airflow DAG for periodic
data ingestion.

## Quick start (Windows PowerShell)

```powershell
python -m venv .venv
. .\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\windows_env.ps1
python .\scripts\init_db.py --db storage/support_queries.db --csv data/seed/seed_support_queries.csv
mlflow ui --backend-store-uri "file:artifacts/mlruns" --default-artifact-root "artifacts" --port 5000
python .\train.py --db storage/support_queries.db --mlflow_uri file:artifacts/mlruns --C 1.0 --class_weight balanced
uvicorn app.app:app --reload --port 8000
```

### Test API
```powershell
curl -X POST http://localhost:8000/predict ^
  -H "Content-Type: application/json" ^
  -d "{\"texts\": [\"Refund still not processed after 7 days.\", \"App crashes after update on login.\"]}"
  
curl -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d '{"texts": ["Refund still not processed after 7 days."]}'
curl -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d '{"texts": ["App crashes when uploading file."]}'
```

### Dockerize API
```powershell
docker build -t csq-api:latest .
docker run --rm -p 8000:8000 -v ${PWD}\models:/app/models csq-api:latest
```

### Airflow
```powershell
docker compose -f docker-compose.airflow.yml up -d
# open http://localhost:8080 (admin / admin), enable and trigger ingest_new_data
python .\scripts\generate_synth_data.py  # will drop CSV into data/new for ingestion
```

### Retrain after ingestion
```powershell
python .\train.py --db storage/support_queries.db --mlflow_uri file:artifacts/mlruns
```

See `train.py`, `app/app.py`, `dags/ingest_new_data_dag.py`, and `scripts/` for details.
