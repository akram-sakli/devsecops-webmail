#!/usr/bin/env bash
set -euo pipefail
URL="${1:-http://localhost:8888}"

curl -fsS "$URL/" -o /tmp/home.html
echo "OK : la page d'accueil repond"
grep -qi snappymail /tmp/home.html
echo "OK : c'est bien SnappyMail"
curl -fsS "$URL/?admin" -o /dev/null
echo "OK : la page admin repond"
