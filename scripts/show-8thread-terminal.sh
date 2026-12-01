#!/usr/bin/env bash
set -euo pipefail
clear
printf '\033]0;BOLT 8-thread evidence\007'
echo "BOLT 8-thread false-sharing A/B  |  $(date '+%Y-%m-%d %H:%M:%S')"
echo
echo '$ for i in $(seq 1 5); do'
echo '>   r=$(/tmp/fs8.reorder | awk "{print \$1}")'
echo '>   a=$(/tmp/fs8.align   | awk "{print \$1}")'
echo '>   echo "run$i reorder=$r align=$a"'
echo '> done'
echo "run,reorder,align" >/tmp/fs8-shot.csv
for i in $(seq 1 5); do
  r=$(/tmp/fs8.reorder | awk '{print $1}')
  a=$(/tmp/fs8.align | awk '{print $1}')
  printf 'run%-2d reorder=%s align=%s\n' "$i" "$r" "$a"
  echo "$i,$r,$a" >>/tmp/fs8-shot.csv
done
echo
echo '$ python3 - <<EOF'
python3 - <<'PY'
import csv, statistics
rows = list(csv.DictReader(open('/tmp/fs8-shot.csv')))
r = [float(x['reorder']) for x in rows]
a = [float(x['align']) for x in rows]
mr, ma = statistics.median(r), statistics.median(a)
print(f"n={len(r)}")
print(f"reorder median={mr:.6f}s mean={statistics.mean(r):.6f}s")
print(f"align   median={ma:.6f}s mean={statistics.mean(a):.6f}s")
print(f"median gain={(mr-ma)/mr*100:.2f}%")
PY
echo 'EOF'
echo
echo
echo "layout addresses are shown in the separate address screenshot"
echo "screenshot window will stay open for 60s"
sleep 60
