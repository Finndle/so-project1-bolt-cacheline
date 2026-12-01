#!/usr/bin/env bash
set -euo pipefail
clear
printf '\033]0;BOLT address evidence\007'
echo "BOLT layout addresses  |  $(date '+%Y-%m-%d %H:%M:%S')"
echo
echo '$ nm -n /tmp/fs8.reorder | grep -E " g[0-7]$"'
nm -n /tmp/fs8.reorder | grep -E ' g[0-7]$'
echo
echo '$ nm -n /tmp/fs8.align | grep -E " g[0-7]$"'
nm -n /tmp/fs8.align | grep -E ' g[0-7]$'
echo
echo "screenshot window will stay open for 60s"
sleep 60
