#!/usr/bin/env python3
"""훅 키트 설치(맥·윈도우 공통). 프로젝트 폴더에서 실행한다. install.sh·install.ps1 이 부른다.
  python3 kit_setup.py <내려받은 폴더> --launcher python3 [--abs-path]
settings.json 은 백업한 뒤 이 키트의 항목만 바꾼다. 다시 실행하면 업데이트된다."""
import argparse, json, os, shutil, sys, time

HFK, LOG = ".claude/hooks/hfk", ".claude/hooks/worklog"
LOGGER = f"{LOG}/post_action_log.py"  # 업무일지 키트와 같은 위치라 둘 다 설치해도 한 번만 적는다
EDIT = "Edit|Write|MultiEdit"
WANT = [
    ("UserPromptSubmit", None, f"{HFK}/last_message.py", ""),
    ("UserPromptSubmit", None, f"{HFK}/codex_check.py", "show"),
    ("PreToolUse", EDIT, f"{HFK}/text_archive.py", "before"),
    ("PostToolUse", EDIT, f"{HFK}/text_archive.py", "after"),
    ("PostToolUse", EDIT, f"{HFK}/text_check.py", ""),
    ("PostToolUse", "Edit|Write|MultiEdit|NotebookEdit|Bash|mcp__.*", LOGGER, ""),
    ("Stop", None, f"{HFK}/codex_check.py", "stop"),
]
COPY = [(f, f"{HFK}/{f}") for f in ("kit_common.py", "last_message.py", "text_archive.py", "text_check.py", "codex_check.py")]
COPY += [(f, f"{LOG}/{f}") for f in ("worklog_common.py", "post_action_log.py")]
ONCE = [("rules.txt", "글-검수-규칙.txt"), ("codex-switch.txt", "codex-검토.txt")]  # 내가 고치는 파일이라 덮지 않는다


def merge(s, launcher, root):
    hooks = s.setdefault("hooks", {})
    for event in dict.fromkeys(w[0] for w in WANT):
        kept = []
        for e in hooks.get(event, []):
            e["hooks"] = [h for h in e.get("hooks", [])
                          if not any(k in h.get("command", "").replace("\\", "/") for k in (HFK + "/", LOGGER))]
            if e["hooks"]:
                kept.append(e)
        for ev, matcher, script, arg in WANT:
            if ev == event:
                cmd = f'{launcher} "{root}/{script}"' + (f" {arg}" if arg else "")
                kept.append({**({"matcher": matcher} if matcher else {}), "hooks": [{"type": "command", "command": cmd}]})
        hooks[event] = kept
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--launcher", default="python3")
    ap.add_argument("--abs-path", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    p = ".claude/settings.json"
    s = {}
    if os.path.exists(p):
        with open(p, encoding="utf-8-sig") as f:
            raw = f.read()
        try:
            s = json.loads(raw) if raw.strip() else {}
        except ValueError:
            print(f"{p} 가 올바른 JSON 이 아니라 설치하지 않았습니다. 고친 뒤 다시 실행해 주세요.")
            return 1
        shutil.copy(p, f"{p}.bak-{time.strftime('%Y%m%d-%H%M%S')}")
    for src, dst in COPY:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy(os.path.join(a.src, src), dst)
    for src, dst in ONCE:
        if not os.path.exists(dst):
            shutil.copy(os.path.join(a.src, src), dst)
    root = os.getcwd().replace("\\", "/") if a.abs_path else "$CLAUDE_PROJECT_DIR"
    merge(s, a.launcher, root)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
