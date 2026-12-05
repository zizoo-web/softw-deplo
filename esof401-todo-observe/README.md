# ESOF401 Final Assignment - Deploy and Observe a To-do API

Small Flask to-do service, packaged with **Docker**, built/tested/packaged by **GitHub Actions**, monitored with **Prometheus + Grafana**, and (bonus) logged with **Loki** (collected by Grafana Alloy).

Author: `<NAME SURNAME>` - Student ID `<STUDENT_ID>`

## Endpoints
| Endpoint | Purpose |
|---|---|
| `GET /health` | health status |
| `GET /todos`, `POST /todos` `{"title": "..."}` | list / create items |
| `GET /todos/<id>` | read one item (404 if missing) |
| `GET /metrics` | Prometheus metrics |
| `GET /demo/slow?s=1.5`, `GET /demo/error` | produce a slow request / a 500 error for the demo |

## Run everything
```bash
export STUDENT_ID=<your id>          # appears in every log line
docker compose up --build -d
./scripts/traffic.sh                 # normal requests, 404/400, slow requests, 500 errors
```
| Service | URL |
|---|---|
| App | http://localhost:5000/health |
| Prometheus (targets, alerts) | http://localhost:9090 |
| Grafana (admin / `$GRAFANA_PASSWORD`, default `admin`) | http://localhost:3000 - dashboard *ESOF401 - To-do app* |

In Grafana > Explore > Loki try `{container="todo-app"}`, `{container="todo-app", level="ERROR"}` and `{container="todo-app"} |= "404"`.

## Tests
```bash
pip install -r requirements-dev.txt && python -m pytest -v
```

## CI/CD
`.github/workflows/ci.yml`: install -> pytest -> docker build -> container smoke test -> push to GHCR (main branch only, uses the built-in `GITHUB_TOKEN`; no secrets are stored in the repo).

## Layout
`app/` code · `tests/` · `Dockerfile` · `docker-compose.yml` · `prometheus/` · `grafana/` · `loki/` · `alloy/` · `docs/` (diagram, evidence)
