#!/bin/sh
# r43: a real LLM as the teacher of the child (it asks for your API key and a limit in dollars first). See OSHIEKATA.txt
HERE="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
for P in python3.14 python3.13 python3.12 python3; do
  if command -v "$P" >/dev/null 2>&1 && "$P" -c 'import sys;sys.exit(sys.version_info<(3,12))' 2>/dev/null; then
    exec "$P" -X utf8 -B "$HERE/system/tools/llm_sensei.py" "$@"
  fi
done
echo "Python 3.12 以上が見つかりません。https://www.python.org/downloads/ から入れて、もう一度開いてください。"
exit 1
