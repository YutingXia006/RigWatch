# RigWatch

Real-time hardware monitoring pipeline for a personal gaming PC (i9-12900K, RX6950XT, 32GB RAM). Reads live CPU, GPU and RAM metrics via HWiNFO64, streams them through Apache Kafka, processes with Apache Spark Streaming, stores in PostgreSQL on AWS RDS and transforms with dbt. Fully containerized with Docker and provisioned with Terraform.

---

## Architecture

```text
HWiNFO64 (Shared Memory)
        ↓
  producer.py (Python)
        ↓
   Apache Kafka
        ↓
  Spark Streaming
        ↓
 PostgreSQL (AWS RDS)
        ↓
       dbt
        ↓
  stg_sensor_data → avg_sensor_data
```

> Phase 3 (coming): dbt → IsolationForest Model → FastAPI → Kubernetes → Grafana

---

## Stack

| Layer          | Technology                                                       |
| -------------- | ---------------------------------------------------------------- |
| Data Source    | HWiNFO64 Shared Memory                                           |
| Streaming      | Apache Kafka, Apache Spark Streaming                             |
| Storage        | PostgreSQL on AWS RDS                                            |
| Transformation | dbt                                                              |
| Infrastructure | Terraform, Docker, Docker Compose                                |
| Cloud          | AWS (RDS, S3, IAM)                                               |
| Coming         | Kubernetes, FastAPI, MLflow, Prometheus, Grafana, GitHub Actions |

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
```

---

## Quick Start

### Prerequisites

- Docker Desktop
- Terraform
- Python 3.8+
- HWiNFO64 with Shared Memory Support enabled
- AWS account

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

### Stop Everything

```powershell
# Ctrl+C in Spark terminal
# Ctrl+C in Producer terminal
docker-compose down
cd ../terraform-aws
terraform destroy   # Important — RDS costs money!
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
- [ ] Phase 3 — MLOps (Anomaly detection with IsolationForest, FastAPI model serving, MLflow, Kubernetes, Prometheus + Grafana, GitHub Actions CI/CD)
- [ ] Phase 4 — Demo dashboard (Streamlit) and full documentation
