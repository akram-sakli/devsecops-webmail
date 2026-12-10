#!/usr/bin/env bash
set -euo pipefail
[ "$(git branch --show-current)" = "main" ] || exit 0
git fetch -q origin main
NEW=$(git rev-parse origin/main)
[ "$NEW" != "$(cat .git/deployed 2>/dev/null)" ] || exit 0
git merge -q --ff-only origin/main
docker compose -f app/docker-compose.yml up -d
for i in $(seq 1 30); do
  curl -sf http://localhost:8080 > /dev/null && break
  sleep 2
done
bash tests/smoke.sh http://localhost:8080
echo "$NEW" > .git/deployed
echo "$(date) : deploiement de ${NEW:0:7} OK"
