$env:USE_WANDB = "1"
$env:WANDB_MODE = "offline"
$env:WANDB_PROJECT = "csq-classifier"

$env:MLFLOW_TRACKING_URI = "file:artifacts/mlruns"
$env:DB_PATH = "storage/support_queries.db"

Write-Host "Environment variables set for Windows session."
