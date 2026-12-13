#!/bin/bash
while true; do
  for endpoint in "/" "/health" "/work" "/error"; do
    printf "%s " "$endpoint"
    curl -sS --max-time 5 -o /dev/null -w "HTTP %{http_code}\n" \
      "http://127.0.0.1:8000$endpoint" || true
  done
  sleep 2
done
