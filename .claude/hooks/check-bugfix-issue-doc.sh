#!/bin/bash
# 버그 수정 커밋 시 docs/issues/ 문서 포함 여부를 체크합니다.
# exit 0: 통과, exit 2: 차단

INPUT=$(cat)
COMMAND=$(echo "$INPUT" | jq -r '.tool_input.command // empty')

# git commit 명령이 아니면 통과
if ! echo "$COMMAND" | grep -q "git commit"; then
  exit 0
fi

# 커밋 메시지에 버그 수정 관련 키워드가 있는지 확인
if echo "$COMMAND" | grep -qiE '(수정|fix|버그|bug|크래시|crash|오류|에러)'; then
  # docs/issues/ 파일이 staged 되어 있는지 확인
  if ! git diff --cached --name-only | grep -q "^docs/issues/"; then
    echo "⚠️ 버그 수정 커밋에 이슈 문서가 포함되지 않았습니다." >&2
    echo "docs/issues/{번호}_{slug}.md 파일을 작성하여 같은 커밋에 포함해주세요." >&2
    echo "(단순 오타나 자명한 수정은 무시해도 됩니다)" >&2
    exit 2
  fi
fi

exit 0
