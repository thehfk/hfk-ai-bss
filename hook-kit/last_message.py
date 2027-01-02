#!/usr/bin/env python3
"""UserPromptSubmit: 마지막 메시지를 대화별로 적고, 30분 넘게 비운 대화면 하던 일을 먼저 요약하게 한다.
같은 때의 훅은 동시에 돌기 때문에 '읽고 나서 쓰기'를 한 파일에 둔다."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit_common import read_input, project, sid, state_dir

GAP_MIN = 30


def main():
    data = read_input()
    s = sid(data)
    if not s:
        return
    path = os.path.join(state_dir(project(data)), f"last-message-{s}.json")
    prev = {}
    try:
        with open(path, encoding="utf-8") as f:
            prev = json.load(f)
    except (OSError, ValueError):
        pass
    now = time.time()
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"time": now, "when": time.strftime("%Y-%m-%d %H:%M"), "message": str(data.get("prompt") or "")},
                  f, ensure_ascii=False, indent=2)
    minutes = int((now - prev.get("time", now)) // 60)
    if minutes < GAP_MIN:
        return
    gap = f"{minutes}분" if minutes < 60 else f"{minutes // 60}시간 {minutes % 60}분"
    print(f"[오래 비운 대화] 사용자가 {gap} 만에 돌아왔습니다. 아래 요청을 처리하기 전에 이 대화에서 하던 일을 "
          "5줄 이내로 먼저 보여 주세요(하려던 일 / 끝낸 곳 / 다음 할 일 / 확인을 기다리는 것).\n"
          f"사용자가 {prev.get('when', '')}에 보낸 마지막 메시지: {prev.get('message', '')[:500]}")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
