#!/usr/bin/env bash
# اجرای چند instance از backend روی پورت‌های 5001 تا 5003
cd "$(dirname "$0")/.."
mkdir -p .run
for port in 5001 5002 5003; do
  python3 backend/app.py $port > .run/backend-$port.log 2>&1 &
  echo $! > .run/backend-$port.pid
  echo "started backend on $port (pid $!)"
done
