#!/usr/bin/env bash
# Generate normal traffic, 404s, 400s, slow requests and 500 errors.
BASE=${1:-http://localhost:5000}
for i in $(seq 1 40); do
  curl -s -o /dev/null -X POST $BASE/todos -H 'Content-Type: application/json' -d "{\"title\":\"task $i\"}"
  curl -s -o /dev/null $BASE/todos
  curl -s -o /dev/null $BASE/health
done
for i in 1 2 3; do curl -s -o /dev/null $BASE/todos/9999; done            # 404 -> WARNING
curl -s -o /dev/null -X POST $BASE/todos -H 'Content-Type: application/json' -d '{}'  # 400 -> WARNING
for i in $(seq 1 8); do curl -s -o /dev/null $BASE/demo/error; done       # 500 -> ERROR
for i in 1 2 3; do curl -s -o /dev/null "$BASE/demo/slow?s=1.5"; done     # slow requests
echo "traffic done"
