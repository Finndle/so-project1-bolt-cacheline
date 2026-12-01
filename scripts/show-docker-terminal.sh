#!/usr/bin/env bash
set -euo pipefail
clear
printf '\033]0;BOLT Docker evidence\007'
echo "BOLT Docker clean-room  |  $(date '+%Y-%m-%d %H:%M:%S')"
echo
echo '$ docker.exe run --rm bolt-data-align:hardening | tail -8'
docker.exe run --rm bolt-data-align:hardening | tail -8
echo
echo "screenshot window will stay open for 60s"
sleep 60
