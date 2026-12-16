#!/usr/bin/env bash
LOG=${1:-/var/log/nginx/project_access.log}

echo "== nginx status =="
curl -s http://127.0.0.1:8081/nginx_status

echo "== backends =="
for p in 5001 5002 5003; do
  echo "$p: $(curl -s -m 2 -o /dev/null -w '%{http_code}' localhost:$p)"
done

count() { grep -o "\"$1\":\"\{0,1\}[^,\"}]*" "$LOG" | cut -d: -f2- | tr -d '"' | sort | uniq -c | sort -rn; }

echo "== status codes ==";  count status
echo "== cache ==";         count cache
echo "== upstreams ==";     count upstream
