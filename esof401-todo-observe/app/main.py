"""Small to-do API used for ESOF401 final assignment (deploy + observe).

Endpoints: GET /health, GET|POST /todos, GET /todos/<id>
Helpers for the demo: GET /demo/slow, GET /demo/error, GET /metrics
"""
import json
import logging
import os
import sys
import time
from datetime import datetime, timezone

from flask import Flask, jsonify, request, g
from prometheus_client import (Counter, Histogram, Gauge, generate_latest,
                               CONTENT_TYPE_LATEST)

OWNER = os.getenv("STUDENT_ID", "STUDENT_ID_HERE")  # shown in every log line


class JsonFormatter(logging.Formatter):
    """Write every log record as one JSON line (easy for Loki to parse)."""

    def format(self, record):
        data = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "msg": record.getMessage(),
            "owner": OWNER,
        }
        data.update(getattr(record, "extra", {}))
        if record.exc_info:
            data["exc"] = self.formatException(record.exc_info)
        return json.dumps(data)


def make_logger():
    log = logging.getLogger("todo")
    if not log.handlers:
        h = logging.StreamHandler(sys.stdout)
        h.setFormatter(JsonFormatter())
        log.addHandler(h)
    log.setLevel(os.getenv("LOG_LEVEL", "INFO"))
    log.propagate = False
    return log

REQUESTS = Counter("http_requests_total", "Total HTTP requests",
                   ["method", "endpoint", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Request latency",
                    ["endpoint"],
                    buckets=(.005, .01, .025, .05, .1, .25, .5, 1, 2.5, 5))
TODO_COUNT = Gauge("todo_items", "Number of stored to-do items")


def create_app():
    app = Flask(__name__)
    log = make_logger()
    todos, counter = {}, {"next": 1}

    @app.before_request
    def start():
        g.t0 = time.perf_counter()

    @app.after_request
    def finish(resp):
        endpoint = request.url_rule.rule if request.url_rule else "unmatched"
        took = time.perf_counter() - g.t0
        if endpoint != "/metrics":
            REQUESTS.labels(request.method, endpoint, resp.status_code).inc()
            LATENCY.labels(endpoint).observe(took)
            lvl = logging.ERROR if resp.status_code >= 500 else (
                logging.WARNING if resp.status_code >= 400 else logging.INFO)
            log.log(lvl, "request handled", extra={"extra": {
                "method": request.method, "path": request.path,
                "status": resp.status_code, "ms": round(took * 1000, 1)}})
        return resp

    @app.get("/health")
    def health():
        return jsonify(status="ok", owner=OWNER, items=len(todos))

    @app.get("/todos")
    def list_todos():
        return jsonify(list(todos.values()))

    @app.post("/todos")
    def add_todo():
        body = request.get_json(silent=True) or {}
        title = str(body.get("title", "")).strip()
        if not title:
            return jsonify(error="title is required"), 400
        item = {"id": counter["next"], "title": title, "done": False}
        todos[item["id"]] = item
        counter["next"] += 1
        TODO_COUNT.set(len(todos))
        return jsonify(item), 201

    @app.get("/todos/<int:tid>")
    def get_todo(tid):
        if tid not in todos:
            return jsonify(error="not found"), 404
        return jsonify(todos[tid])

    @app.get("/demo/slow")
    def slow():
        time.sleep(float(request.args.get("s", 1.5)))
        return jsonify(status="slow but ok")

    @app.get("/demo/error")
    def boom():
        try:
            1 / 0
        except ZeroDivisionError:
            log.error("simulated failure", exc_info=True)
        return jsonify(error="internal error"), 500

    @app.get("/metrics")
    def metrics():
        return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

    log.info("application started")
    return app


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=5000)
