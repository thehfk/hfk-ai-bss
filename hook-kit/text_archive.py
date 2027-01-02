#!/usr/bin/env python3
"""PreToolUse·PostToolUse(Edit|Write|MultiEdit): 글을 고치기 전과 고친 뒤를 '수정-기록/날짜/' 에 나란히 남긴다.
  text_archive.py before | after"""
import datetime, hashlib, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit_common import read_input, project, sid, state_dir, archive_dir, text_target


def main():
    data = read_input()
    proj = project(data)
    target = text_target(data, proj)
    if not target:
        return
    key = hashlib.sha256(f"{data.get('tool_use_id')}|{target}".encode()).hexdigest()[:16]
    pending = os.path.join(state_dir(proj), f"before-{key}")
    if sys.argv[1] == "before":
        if os.path.exists(target):
            shutil.copyfile(target, pending)
        return
    now = datetime.datetime.now()
    stem, ext = os.path.splitext(os.path.basename(target))
    base = os.path.join(archive_dir(proj, now), f"{now:%H%M%S}-{key[:4]}_{stem[:60]}")
    if os.path.exists(pending):
        shutil.move(pending, f"{base}_수정전{ext}")
    shutil.copyfile(target, f"{base}_수정후{ext}")
    # Codex 검토 훅이 읽는 '이번에 고친 글' 목록
    with open(os.path.join(state_dir(proj), f"changed-{sid(data)}.txt"), "a", encoding="utf-8") as f:
        f.write(target + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
