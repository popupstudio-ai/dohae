---
name: update-skill-agent-list
description: docs/skill_agent_list/skill_agent_list.md를 자동 생성합니다
user-invocable: true
---

# Skill & Agent 목록 자동 생성

`.claude/skills/`와 `.claude/agents/` 폴더를 스캔하여 `docs/skill_agent_list/skill_agent_list.md`를 자동 생성합니다.

## 실행 절차

### 1. Skills 스캔

`.claude/skills/` 하위의 모든 `SKILL.md` 파일을 읽습니다.

각 SKILL.md의 frontmatter에서 추출할 정보:
- `name`: 슬래시 커맨드명
- `description`: 설명
- `argument-hint`: 인자 (없으면 "없음")
- `user-invocable`: true인 것만 포함

### 2. Agents 스캔

`.claude/agents/` 하위의 모든 `.md` 파일을 읽습니다.

각 파일에서 추출할 정보:
- 파일명 (확장자 제외) → 에이전트명
- 첫 번째 `#` 헤더의 `—` 뒤 텍스트 → 설명
- "호출 시점" 또는 "Called by" 섹션 → 호출 시점

### 3. 문서 생성

아래 형식으로 `docs/skill_agent_list/skill_agent_list.md`를 생성합니다:

```markdown
# Skill Agent List

Claude Code에서 사용 가능한 slash command(skill)와 sub-agent 목록.

---

## Skills (Slash Commands)

| 명령 | 설명 | 인자 |
|------|------|------|
| `/{name}` | {description} | {argument-hint 또는 "없음"} |

### Skill 파일 위치

(디렉토리 트리)

---

## Sub-agents

| 에이전트 | 설명 | 호출 시점 |
|----------|------|-----------|
| **{name}** | {description} | {when} |

### Agent 파일 위치

(디렉토리 트리)

---

## 자동 실행 규칙 (CLAUDE.md)

| 규칙 | 트리거 |
|------|--------|
| `docs/issues/` 작성 강제 | 버그 수정 커밋 시 (hook이 차단) |
| `docs/structures/` 작성 | 아키텍처/구조 변경 시 |
| `docs/plans/` 작성 | 큰 기능 구현 계획 시 (plan 모드) |
| `docs/features/` 작성 | 기능 완성 시 (`/feature-doc`) |
| `docs/guides/` 작성 | 고객 테스트 필요 시 (`/client-guide`) |
```

### 4. 완료 보고

생성된 문서의 경로와 스캔된 skill/agent 개수를 사용자에게 보고합니다.

## 규칙
- `user-invocable: false`이거나 명시되지 않은 스킬은 제외
- 에이전트 설명을 파싱할 수 없으면 파일 첫 줄 사용
- `docs/skill_agent_list/` 디렉토리가 없으면 생성
- 기존 파일이 있으면 덮어쓰기
