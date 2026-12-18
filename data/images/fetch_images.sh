#!/bin/bash
# page images (voynichese.com 'glance/color/large' derivatives of the Beinecke scans), one per page
python3 - <<'PY' > urls.txt
import gzip, json
d = json.load(gzip.open("../../external/voynich-spatial/vms-spatial/data/manuscript/spatial_review.json.gz"))
for k, p in d["pages"].items():
    print(k, p["display_image"])
PY
while read name url; do
  [ -s "$name.jpg" ] && continue
  curl -fsSL -A "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0" -o "$name.jpg" "$url" || echo "FAIL $name" >> failures.txt
  sleep 0.4
done < urls.txt
