# RigWatch

Real-time hardware monitoring pipeline for a personal gaming PC (i9-12900K, RX6950XT, 32GB RAM). Reads live CPU, GPU and RAM metrics via HWiNFO64, streams them through Apache Kafka, processes with Apache Spark Streaming, stores in PostgreSQL on AWS RDS and transforms with dbt. Fully containerized with Docker and provisioned with Terraform.

---

## Architecture

![RigWatch Architecture](./docs/rigwatch_architecture.svg)

---

## Stack

| Layer          | Technology                             |
| -------------- | -------------------------------------- |
| Data Source    | HWiNFO64 Shared Memory                 |
| Streaming      | Apache Kafka, Apache Spark Streaming   |
| Storage        | PostgreSQL on AWS RDS                  |
| Transformation | dbt                                    |
| Infrastructure | Terraform, Docker, Docker Compose      |
| Cloud          | AWS (RDS, S3, IAM)                     |
| MLOps          | MLflow, IsolationForest (scikit-learn) |
| Model Serving  | FastAPI, uvicorn                       |
| Orchestration  | Kubernetes (minikube)                  |
| Monitoring     | Prometheus, Grafana                    |
| CI/CD          | GitHub Actions                         |

---

## Metrics Monitored

- CPU Package Temperature (°C)
- CPU Total Load (%)
- GPU Temperature (°C)
- GPU Utilization (%)
- Physical Memory Load (%)

---

## Project Structure

```text
RigWatch/
  kafka-pipline/
    docker-compose.yml        # Kafka + Zookeeper + Spark
    producer.py               # Reads HWiNFO64, sends to Kafka
    consumer.py               # Test consumer
    spark_jobs/
      stream_processor.py     # Kafka → Spark → PostgreSQL
    jars/
      postgresql-42.7.3.jar   # JDBC Driver
  terraform-aws/
    main.tf                   # RDS PostgreSQL instance
    variables.tf              # Variable definitions
    .gitignore                # terraform.tfvars excluded
  dataflow_dbt/
    models/
      stg_sensor_data.sql     # Cleans raw sensor data
      avg_sensor_data.sql     # Aggregates per minute
      schema.yml              # dbt tests and docs
  mlops/
    rigwatch_ml/
      __init__.py             # Python package
      features.py             # Feature names and constants
      train.py                # IsolationForest training + MLflow logging
      predict.py              # Prediction logic
    api/
      main.py                 # FastAPI app
      requirements.txt        # API dependencies
    models/
      isolation_forest.pkl    # Trained model
      model_meta.json         # Model metadata
    data/
      sensor_data.csv         # Training data (2000 rows)
    k8s/
      deployment.yml          # Kubernetes Deployment
      service.yaml            # Kubernetes Service
      servicemonitor.yaml     # Prometheus ServiceMonitor
    Dockerfile                # API container image
```

---

## Quick Start

### Prerequisites

- Docker Desktop
- Terraform
- Python 3.11+
- HWiNFO64 with Shared Memory Support enabled
- AWS account
- minikube
- kubectl
- Helm

### 1. Start AWS Infrastructure

```powershell
cd terraform-aws
terraform apply
```

### 2. Configure environment

Create `kafka-pipline/.env`:

```text
DB_PASSWORD=your_password
```

### 3. Start Kafka + Spark

```powershell
cd kafka-pipline
docker-compose up -d
```

### 4. Start Producer

```powershell
venv\Scripts\activate
python producer.py
```

### 5. Start Spark Streaming Job

```powershell
docker-compose exec --user root spark /opt/spark/bin/spark-submit `
  --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0 `
  --jars /opt/jars/postgresql-42.7.3.jar `
  /opt/spark_jobs/stream_processor.py
```

### 6. Run dbt Transformations

```powershell
cd dataflow_dbt
dbt run
dbt test
```

### 7. Train Anomaly Detection Model

```powershell
cd mlops
# Terminal 1
mlflow server --host 0.0.0.0 --port 5000

# Terminal 2
python rigwatch_ml/train.py
```

### 8. Start FastAPI (local)

```powershell
uvicorn api.main:app --reload --port 8000
```

API docs available at `http://localhost:8000/docs`

### 9. Deploy to Kubernetes

```powershell
minikube start
minikube docker-env --shell powershell | Invoke-Expression
docker build -t rigwatch-api:latest .
kubectl apply -f k8s/deployment.yml
kubectl apply -f k8s/service.yaml
minikube service rigwatch-api --url
```

### 10. Start Monitoring (Prometheus + Grafana)

Install kube-prometheus-stack via Helm (first time only):

```powershell
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm install monitoring prometheus-community/kube-prometheus-stack --namespace monitoring --create-namespace
```

Configure Prometheus to scrape the FastAPI metrics (first time only):

```powershell
kubectl create secret generic rigwatch-scrape-config -n monitoring --from-literal=config.yaml="
- job_name: rigwatch-api
  static_configs:
  - targets: ['<pod-ip>:8000']
  metrics_path: /metrics
  scrape_interval: 15s
"
kubectl patch prometheus monitoring-kube-prometheus-prometheus -n monitoring --type=merge -p '{\"spec\":{\"additionalScrapeConfigs\":{\"name\":\"rigwatch-scrape-config\",\"key\":\"config.yaml\"}}}'
```

Get pod IP:

```powershell
kubectl get endpoints rigwatch-api -n default
```

Start port-forwards (each in a separate terminal):

```powershell
kubectl --namespace monitoring port-forward svc/monitoring-grafana 3000:80 -n monitoring
```

```powershell
kubectl --namespace monitoring port-forward svc/monitoring-kube-prometheus-prometheus 9090:9090
```

Grafana available at `http://localhost:3000` (admin / see secret)
Prometheus available at `http://localhost:9090`

### Stop Everything

```powershell
# --- Pipeline ---
# Ctrl+C in Spark terminal
# Ctrl+C in Producer terminal
docker-compose down
cd ../terraform-aws
terraform destroy   # Important — RDS costs money!

# --- MLOps ---
# Ctrl+C in Grafana Port-Forward terminal
# Ctrl+C in Prometheus Port-Forward terminal
# Ctrl+C in minikube service terminal
minikube stop
```

---

## dbt Models

**stg_sensor_data** — cleans raw sensor data, converts Unix timestamp, filters nulls.

**avg_sensor_data** — aggregates all metrics per minute per source.

![stg_sensor_data -> avg_sensor_data](./docs/lineage_db_graph.png)

---

## Roadmap

- [x] Phase 1 — AWS infrastructure (EC2, S3, RDS, IAM, Terraform)
- [x] Phase 2 — Streaming pipeline (Kafka, Spark, PostgreSQL, dbt)
- [x] Phase 3 — MLOps (IsolationForest anomaly detection, FastAPI model serving, MLflow Model Registry, Kubernetes, Prometheus + Grafana)
- [x] Phase 3 — GitHub Actions CI/CD (coming)
- [x] Phase 4 — Full documentation
