# TaskFlow Production Runbook & Peer Handover Guide (Week 7)

## 🚀 1. Quickstart: Fresh Checkout Deployment

### Prerequisites:
- Docker Engine 24.0+
- Docker Compose v2.20+
- Port 8000 (API) and 5432 (Postgres) free on host

### Step 1: Clone & Configure Environment
```bash
git clone <repo-url> taskflow-backend
cd taskflow-backend
cp .env.example .env
```

### Step 2: Start Core Services
```bash
# Starts PostgreSQL (db) and FastAPI (api) with persistent volume
docker compose up -d --build
```

### Step 3: Verify Startup & Readiness
```bash
# Process liveness
curl http://localhost:8000/health/live

# Database readiness
curl http://localhost:8000/health/ready
```

---

## 🛑 2. Teardown & Data Retention Rules

### Non-Destructive Shutdown (Preserves Database Records):
```bash
docker compose down
```
> [!IMPORTANT]
> This halts containers and networks but **preserves** the `taskflow_postgres_data` volume. User tasks survive this operation.

### Destructive Teardown (Purges All Course Data):
```bash
docker compose down -v
```
> [!CAUTION]
> The `-v` flag deletes all persistent Docker volumes, permanently erasing user accounts and task records.

---

## 🧪 3. Starting Optional Supporting Labs
```bash
# Starts Redis and background workers alongside core services
docker compose --profile supporting up -d
```
