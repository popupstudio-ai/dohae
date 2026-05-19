---
name: release
description: 릴리즈 자동화 (커밋 → 태그 → 프로덕션 배포)
user-invocable: true
argument-hint: "[version-bump-type: major|minor|patch|x.x.x]"
---

# 릴리즈 자동화

`/release [version]` 형식으로 호출합니다. 기본값은 `minor` 입니다.

## 실행 절차

### 1. 변경사항 분석
```bash
git status
git log --oneline -10
```
- 커밋되지 않은 변경이 있으면 먼저 커밋 요청

### 2. 버전 결정
- `major`: 대규모 변경 (1.0.0 → 2.0.0)
- `minor`: 기능 추가 (1.0.0 → 1.1.0) — 기본값
- `patch`: 버그 수정 (1.0.0 → 1.0.1)
- `x.x.x`: 직접 지정

### 3. 커밋 및 태그
```bash
git add .
git commit -m "v{version}: {변경 요약}

- {변경사항 1}
- {변경사항 2}"
git tag v{version}
git push origin master --tags
```

### 4. 프로덕션 배포 (해당하는 경우)
- Apache/Gunicorn 설정이 있으면 재시작 안내
- `EXPERT_WEB_PRODUCTION=True`로 프로덕션 서버 재시작

### 5. 검증
- 프로덕션 URL 접속 확인
- 주요 기능 동작 확인

## 커밋 메시지 형식
```
v{version}: {1줄 요약}

- {변경사항}
- {변경사항}
```
