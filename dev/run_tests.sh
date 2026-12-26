#!/bin/sh
# 需要 python3、playwright、node、google-chrome。全部通過時，每項下面沒有 FAIL／ERR。
cd "$(dirname "$0")/.."
python3 - <<'P'
h=open('index.html').read();i=h.rindex('<script>');open('/tmp/bkk.js','w').write(h[i+8:h.index('</script>',i)])
P
node --check /tmp/bkk.js || exit 1
for t in dev/tests/test_*.py; do echo "== $t"; python3 "$t" 2>&1 | grep -E "^ERR|^FAIL|^[A-Za-z._]*Error|bad \[\(|offline:"; done
