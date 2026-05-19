---
name: sync-template
description: 현재 프로젝트의 공통 파일을 standarda-template과 비교하고 선택적으로 반영합니다
user-invocable: true
---

# standarda-template 동기화

현재 프로젝트에서 변경된 공통 파일을 standarda-template과 비교하여 차이를 보여주고, 선택적으로 반영합니다.

## 비교 대상 파일/디렉토리

프로젝트 전용 앱(예: tax_report, parcel_receipt)을 **제외한** 공통 파일:

| 대상 | 설명 |
|------|------|
| `CLAUDE.md` | 코드 패턴, 규칙 (프로젝트 전용 섹션 제외) |
| `.claude/skills/` | 슬래시 커맨드 |
| `.claude/agents/` | 서브에이전트 |
| `.claude/hooks/` | 훅 스크립트 |
| `.claude/settings.json` | 훅 설정 |
| `.claude/settings.local.json` | 권한 설정 |
| `docs/*.md` | 컨벤션 문서 (features/, issues/ 등 내용은 제외, 디렉토리 구조만) |
| `docs/skill_agent_list/` | skill/agent 목록 |
| `.gitignore` | 제외 패턴 |
| `e2e_tests/conftest.py`, `e2e_tests/test_auth.py` | 공통 테스트 |
| `static/css/base.css` | 디자인 시스템 |
| `utils/` | 공통 유틸리티 |
| `accounts/`, `profiles/`, `emails/`, `sms/`, `projects/` | 공통 앱 |
| `templates/home.html`, `templates/accounts/` | 공통 템플릿 |
| `requirements.txt` | 패키지 목록 |
| `.env.example` | 환경변수 템플릿 |

## 제외 대상 (프로젝트 전용)

- 프로젝트 전용 Django 앱 (예: tax_report/, parcel_receipt/)
- 프로젝트 전용 템플릿/CSS/JS (예: templates/tax_report/, static/css/tax_report.css)
- CLAUDE.md의 `## Project-Specific Instructions` 이하
- CLAUDE.md의 `## URL Structure`
- CLAUDE.md의 `## Architecture > Django Apps` 중 프로젝트 전용 앱
- `docs/features/`, `docs/issues/`, `docs/plans/`, `docs/structures/`, `docs/guides/` 내용물
- `credentials/`
- `.env`

## 실행 절차

### 1. 파일 비교
- 위 대상 파일들을 현재 프로젝트와 `/home/ubuntu/standarda-template/{{cookiecutter.project_slug}}/src/` 사이에서 diff 실행
- 파일이 프로젝트에만 있고 템플릿에 없는 경우도 표시
- 템플릿에만 있고 프로젝트에 없는 경우도 표시

### 2. 차이점 보고
차이가 있는 파일을 표로 정리:

| 파일 | 상태 | 요약 |
|------|------|------|
| `.claude/skills/new-skill/SKILL.md` | 프로젝트에만 있음 | 새 스킬 추가됨 |
| `CLAUDE.md` | 내용 다름 | Git Rules 섹션 추가됨 |
| `utils/new_util.py` | 프로젝트에만 있음 | 새 유틸리티 |

### 3. 사용자 확인
- 각 차이에 대해 "템플릿에 반영할까요?" 질문
- 사용자가 선택한 항목만 반영

### 4. 반영
- 선택된 파일을 `/home/ubuntu/standarda-template/{{cookiecutter.project_slug}}/src/`에 복사
- CLAUDE.md의 경우 프로젝트 전용 부분은 제외하고 공통 부분만 반영
- 포트 번호, 프로젝트명 등 하드코딩된 값은 `<PORT>`, `{{ cookiecutter.project_slug }}` 등으로 교체

### 5. git commit & PR 생성

`standarda-template`의 `master`는 branch protection으로 보호됨 — 직접 push 불가. feature branch + PR 플로우로 진행:

```bash
cd /home/ubuntu/standarda-template
git checkout master && git pull
BRANCH="sync/$(date +%Y%m%d-%H%M)"
git checkout -b "$BRANCH"
git add -A
git commit -m "sync: {변경 요약}"
git push -u origin "$BRANCH"
gh pr create --base master \
  --title "sync: {요약}" \
  --body "{반영된 파일 목록과 변경 요약}"
```

생성된 PR URL을 사용자에게 전달. Chris 승인 + merge 후 템플릿 반영 완료.

### 6. 완료 보고
반영된 파일 목록, 교체된 값, **PR URL과 merge 대기 상태**를 사용자에게 보고합니다.

## 규칙
- 템플릿의 cookiecutter 변수(`{{ cookiecutter.xxx }}`)를 깨뜨리지 않도록 주의
- `_copy_without_render`에 포함된 디렉토리의 파일은 cookiecutter 변수를 사용할 수 없음
- 반영 전에 반드시 사용자 확인을 받을 것
- **반영 후 반드시 PR 생성까지 완료할 것** — Chris가 PR을 merge하기 전까지는 cookiecutter가 이전 버전을 받음
