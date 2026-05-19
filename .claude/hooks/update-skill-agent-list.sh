#!/bin/bash
# .claude/skills/ 또는 .claude/agents/ 파일이 커밋에 포함되면
# docs/skill_agent_list/skill_agent_list.md 자동 업데이트를 알립니다.
# exit 0: 통과, exit 2: 차단

INPUT=$(cat)
COMMAND=$(echo "$INPUT" | jq -r '.tool_input.command // empty')

# git commit 명령이 아니면 통과
if ! echo "$COMMAND" | grep -q "git commit"; then
  exit 0
fi

# staged 파일 중 .claude/skills/ 또는 .claude/agents/ 변경이 있는지 확인
if git diff --cached --name-only | grep -qE "^\.claude/(skills|agents)/"; then
  # docs/skill_agent_list/skill_agent_list.md도 staged 되어 있는지 확인
  if ! git diff --cached --name-only | grep -q "^docs/skill_agent_list/"; then
    echo "⚠️ skill 또는 agent가 변경되었지만 docs/skill_agent_list/가 업데이트되지 않았습니다." >&2
    echo "/update-skill-agent-list 를 먼저 실행한 후 커밋에 포함해주세요." >&2
    exit 2
  fi
fi

exit 0
