# Authenticity Validator for Academia (PoC)

Minimal, production-minded PoC for validating academic certificates via OCR and integrity signals.

- Backend: FastAPI (Python)
- Background worker: Celery with Redis
- DB: PostgreSQL (via SQLAlchemy + Alembic)
- Object storage: MinIO in local/dev; ready for AWS S3 by swapping env vars
- OCR: pytesseract + OpenCV (PoC only)
- Hashing: SHA-256 stored in Postgres; files treated as temporary by default
- Containers: Docker + docker-compose

## Quick start (local dev)

Prereqs: Docker Desktop. On Windows PowerShell, use `curl.exe` instead of the PowerShell alias.

1) Copy env file

```powershell
Copy-Item .env.example .env
```

2) Start stack

```powershell
make start
# or
# docker compose up -d --build
```

3) Run DB migrations

```powershell
make migrate
# or
# docker compose run --rm api alembic upgrade head
```

4) API is at http://localhost:8000 (Docs: http://localhost:8000/docs)

5) Test upload (PowerShell)

```powershell
# Replace sample.png with your file path
curl.exe -X POST "http://localhost:8000/api/v1/certificates/upload" `
  -H "Content-Type: multipart/form-data" `
  -F "file=@samples/sample.png" `
  -F "metadata={\"organization_id\":null,\"uploader_user_id\":null}" | ConvertFrom-Json
```

Get result:

```powershell
# Replace <ID> from previous response
curl.exe http://localhost:8000/api/v1/certificates/<ID>
```

MinIO console: http://localhost:9001 (user/pass: minioadmin/minioadmin)

## Switch to AWS S3 (production)

- Provide AWS credentials via IAM role or environment variables.
- Set `.env`:
  - MINIO_* can be left unset/ignored
  - S3_ENDPOINT empty (use AWS default) and AWS_REGION set
  - PERSIST_FILES=true if you want to keep original files and enable presigned URLs

## Project layout

```
app/
  api/v1/certificates.py     # Upload and fetch endpoints
  core/config.py             # Settings via env
  db/session.py              # Async SQLAlchemy session
  models/*.py                # Organization, User, Certificate
  schemas/*.py               # Pydantic schemas
  utils/s3_client.py         # S3/MinIO helper
  utils/hashing.py           # SHA-256 streaming
worker/
  worker.py                  # Celery app
  tasks/ocr_task.py          # OCR pipeline task
  tasks/forgery_check.py     # Placeholder model hook
alembic/                     # Migrations
Dockerfile.api               # API container
Dockerfile.worker            # Worker container
```

## API

- POST /api/v1/certificates/upload
  - multipart/form-data: file + metadata (JSON string)
  - Computes SHA-256, uploads to MinIO, stores DB row (`queued`), enqueues Celery task
- GET /api/v1/certificates/{id}
  - Returns metadata, OCR text, hash, status, optional presigned URL if `PERSIST_FILES=true`

## Notes on security & privacy

- Use HTTPS in production (behind a reverse proxy or API gateway)
- Rotate all credentials and use least-privileged access (IAM roles preferred)
- Never store raw passwords (always store a hashed form, e.g., bcrypt)
- PERSIST_FILES=false by default to avoid holding sensitive documents
- Validate and sanitize all user input

## Development commands

```powershell
make start
make migrate
make logs
make test
make stop
```

## Alembic migrations

- Autogenerate: `docker compose run --rm api alembic revision --autogenerate -m "desc"`
- Apply: `make migrate`

## Where to plug advanced logic

- ML models: `worker/tasks/forgery_check.py` (replace `compute_tamper_score`)
- Blockchain anchoring: augment `worker/tasks/ocr_task.py` to submit and store `blockchain_tx`

## Testing

- Minimal pytest suite is provided for the upload endpoint (monkeypatched storage) and placeholder task.

## License

This PoC is for demonstration only. Review and harden before production.
