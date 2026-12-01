# WMS API

Django REST Framework backend for the Warehouse Management System take-home.

**Repository:** https://github.com/kingpranav21/wms-api  
**UI repository:** https://github.com/kingpranav21/wms-ui  
**Hosted API:** https://wms-api-lime.vercel.app  

**Supported Python:** 3.11–3.14 (developed on 3.14; use 3.12 on Render via `runtime.txt`).

## Local setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export SQLITE_PATH=./db.sqlite3
export EVAL_ADMIN_USERNAME=demo_admin
export EVAL_ADMIN_PASSWORD=local-admin-pass-01
export EVAL_AUDITOR_USERNAME=demo_auditor
export EVAL_AUDITOR_PASSWORD=local-auditor-pass-01
export EVAL_TECHNICIAN_USERNAME=demo_technician
export EVAL_TECHNICIAN_PASSWORD=local-tech-pass-01

python manage.py migrate --noinput
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000 --noreload
```

Health check: `GET /health/` → `{"status":"ok"}`.

## Environment variables

| Variable | Purpose |
| --- | --- |
| `SQLITE_PATH` | SQLite file path (local evaluation) |
| `DATABASE_URL` | Postgres URL for hosted deploys (overrides SQLite) |
| `DJANGO_SECRET_KEY` | Secret key |
| `DJANGO_DEBUG` | `true`/`false` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hosts |
| `CORS_ALLOWED_ORIGINS` | Comma-separated UI origins |
| `EVAL_*_USERNAME` / `EVAL_*_PASSWORD` | Demo account credentials for seed |

## Local vs hosted

- **Local evaluation** uses SQLite via `SQLITE_PATH`.
- **Hosted** uses PostgreSQL via `DATABASE_URL` (Neon on Vercel production; Render Blueprint also supported via `render.yaml`). Schema and behaviour are the same; only the database engine differs.

## Demo usernames

- `demo_admin`
- `demo_auditor`
- `demo_technician`

Passwords come from `EVAL_*` env vars (never committed).

See the UI repository README for full project documentation.
