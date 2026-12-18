#!/bin/bash
# usage: fetch_text.sh URL OUT  -> writes plain text
H=(-H "Accept: text/html,application/xhtml+xml,*/*;q=0.8" -H "Accept-Language: en-US,en;q=0.5" -A "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0")
curl -sL -m 60 "${H[@]}" "$1" -o "$2.raw" -w "%{http_code} $1 %{size_download}\n"
python3 - "$2" <<'PY'
import re,html,sys
s=open(sys.argv[1]+'.raw',encoding='utf-8',errors='replace').read()
s=re.sub(r'(?is)<(script|style).*?</\1>','',s)
s=re.sub(r'(?i)<br\s*/?>|</p>|</tr>|</h\d>|</li>','\n',s)
s=re.sub(r'<[^>]+>',' ',s); s=html.unescape(s)
s=re.sub(r'[ \t]+',' ',s); s=re.sub(r'\n\s*\n+','\n',s)
open(sys.argv[1],'w').write(s)
print(len(s))
PY
