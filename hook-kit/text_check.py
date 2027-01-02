#!/usr/bin/env python3
"""PostToolUse(Edit|Write|MultiEdit): 글을 저장하면 '글-검수-규칙.txt' 의 말과 긴 문장을 찾아 클로드에게 알려 준다."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit_common import read_input, project, text_target, read_text

RULES = "글-검수-규칙.txt"
LONG = 80


def load_rules(proj):
    out = []
    for line in read_text(os.path.join(proj, RULES)).splitlines():
        if line.strip() and not line.startswith("#"):
            find, _, tip = line.partition("=>")
            if find.strip():
                out.append((find.strip(), tip.strip()))
    return out


def added(data):
    """Edit 는 새로 쓴 부분만 본다. 원래 있던 글까지 지적하지 않으려고."""
    ti = data.get("tool_input") or {}
    if data.get("tool_name") == "Write":
        return ti.get("content", "")
    return "\n".join([ti.get("new_string", "")] + [e.get("new_string", "") for e in ti.get("edits", [])])


def scan(text, rules):
    text = re.sub(r"(?s)<(script|style)\b.*?</\1>|```.*?```", "", text)
    text = re.sub(r"<[^>]+>", " ", text)
    hits = [f"'{f}' {text.count(f)}곳" + (f" → {tip}" if tip else "") for f, tip in rules if f in text]
    for s in re.split(r"(?<=[.!?])\s+|\n", text):
        s = s.strip()
        if len(s) > LONG and re.search("[가-힣]", s) and not s.startswith("|"):
            hits.append(f"{len(s)}자 문장 → 두 문장으로 나누기: {s[:40]}…")
    return hits[:20]


def main():
    data = read_input()
    proj = project(data)
    target = text_target(data, proj)
    hits = scan(added(data), load_rules(proj)) if target else []
    if hits:
        msg = (f"[글 검수] {os.path.basename(target)}에서 {len(hits)}가지를 찾았습니다. 클로드가 쓴 문장이면 고치고, "
               "인용문이나 사용자가 직접 쓴 문장이면 그대로 두고 알려 주세요.\n- " + "\n- ".join(hits))
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": msg}},
                         ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
