#!/bin/bash
# HFK 훅 키트 설치 · 맥용 (윈도우는 install.ps1). 프로젝트 폴더에서 실행한다. 다시 실행하면 업데이트된다
#   curl -fsSL https://thehfk.github.io/hfk-ai-bss/hook-kit/install.sh | bash
# 정본: hfk-workspace scripts/hook_kit/ (배포본을 직접 고치지 말 것)
set -euo pipefail
BASE="${HOOK_KIT_BASE:-https://thehfk.github.io/hfk-ai-bss/hook-kit}"
FILES=(kit_common.py last_message.py text_archive.py text_check.py codex_check.py worklog_common.py post_action_log.py kit_setup.py rules.txt codex-switch.txt)

if [ "$PWD" = "$HOME" ] || [ "$PWD" = "/" ]; then
  echo "홈 폴더가 아니라 VS Code에서 연 워크스페이스 폴더 안에서 실행해 주세요."
  exit 1
fi
if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then
  echo "파이썬이 필요합니다. 터미널에 xcode-select --install 을 적어 설치한 뒤 다시 실행해 주세요."
  exit 1
fi
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
for f in "${FILES[@]}"; do curl -fsSL "$BASE/$f" -o "$TMP/$f"; done
python3 "$TMP/kit_setup.py" "$TMP" --launcher python3
echo "설치 완료: $PWD"
echo "VS Code를 완전히 끄고 다시 연 뒤, 이 폴더를 믿는지 묻는 창이 나오면 동의를 눌러 주세요."
