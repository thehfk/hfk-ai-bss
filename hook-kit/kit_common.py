"""훅 키트 공통: 입력 읽기·폴더 위치·세션별 상태. 정본은 hfk-workspace scripts/hook_kit/ (배포본을 직접 고치지 말 것)."""
import datetime, json, os, re, sys

TEXT_EXT = (".md", ".txt", ".html")
SKIP_DIRS = {".claude", ".git", "worklog", "memory", "수정-기록", "node_modules"}
ARCHIVE = "수정-기록"


def read_input():
    """한글 윈도우는 파이프를 cp949 로 읽고 써서 UTF-8 로 고정한다."""
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    raw = sys.stdin.buffer.read().decode("utf-8", "replace")
    return json.loads(raw) if raw.strip() else {}


def project(data):
    return os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd())


def sid(data):
    return re.sub(r"[^\w-]", "", str(data.get("session_id") or ""))[:8]


def _private_folder(path):
    """이 폴더는 git 에 올라가지 않게 한다."""
    os.makedirs(path, exist_ok=True)
    ignore = os.path.join(path, ".gitignore")
    if not os.path.exists(ignore):
        with open(ignore, "w", encoding="utf-8") as f:
            f.write("*\n")
    return path


def state_dir(proj):
    return _private_folder(os.path.join(proj, ".claude", "hooks", "hfk", "state"))


def archive_dir(proj, now=None):
    now = now or datetime.datetime.now()
    d = os.path.join(_private_folder(os.path.join(proj, ARCHIVE)), now.strftime("%Y-%m-%d"))
    os.makedirs(d, exist_ok=True)
    return d


def text_target(data, proj):
    """검수·보관할 글 파일이면 절대경로, 아니면 None. 프로젝트 밖·설정·기록 폴더·CLAUDE.md 는 뺀다."""
    p = (data.get("tool_input") or {}).get("file_path") or ""
    if not p:
        return None
    p = os.path.realpath(os.path.join(data.get("cwd") or proj, p))
    try:
        rel = os.path.relpath(p, proj)
    except ValueError:  # 윈도우에서 드라이브가 다를 때
        return None
    parts = rel.split(os.sep)
    if parts[0] == ".." or SKIP_DIRS & set(parts) or parts[-1] == "CLAUDE.md":
        return None
    return p if p.lower().endswith(TEXT_EXT) else None


def read_text(path):
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        return f.read()
