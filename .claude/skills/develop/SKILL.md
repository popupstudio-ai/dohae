---
name: develop
description: 구조화된 개발 워크플로우 (스펙 기반 개발)
user-invocable: true
argument-hint: "{app_name} {task_description}"
---

# 개발 워크플로우

`/develop {app_name} {task_description}` 형식으로 호출합니다.

## 실행 절차

### 1. 컨텍스트 로드
- 스펙 문서 확인: `docs/features/{app_name}.md` (있으면 로드)
- 기존 구조 문서 확인: `docs/structures/` (있으면 로드)
- 현재 코드 확인: `{app_name}/` 디렉토리 구조 파악
- 관련 테스트 데이터: `test/` 디렉토리 확인

### 2. 개발 계획 제시
- 변경할 파일 목록
- 구현 접근 방식
- 사용자 확인 후 진행

### 3. 구현
- CLAUDE.md의 코드 패턴을 따를 것
- LLM 호출: `standarda_core.llm` 사용 (직접 인스턴스 생성 금지)
- PDF 파싱: `standarda_core.standard_utils` 사용
- JSON 파싱: `parse_json_from_llm()` 사용
- 프론트엔드: vanilla JS, `escapeHtml()` 필수

### 4. 코드 변경 후 서브에이전트 호출
- PDF/Excel 파싱이 포함된 경우: `pdf-parser` 또는 `excel-parser` 에이전트 호출
- API 엔드포인트가 변경된 경우: `api-tester` 에이전트 호출

### 5. 커밋 전 검증
- `spec-verifier` 에이전트를 호출하여 스펙 대비 코드 검증
- 버그 수정인 경우: `docs/issues/{번호}_{slug}.md` 문서 포함 필수

### 6. 구조 문서 자동 생성
개발 완료 후 아래 중 하나라도 해당하면 `docs/structures/{slug}.md` 문서를 자동 생성합니다:

**자동 생성 조건** (하나라도 해당 시):
- 새로운 Django 앱을 생성한 경우
- 새로운 모델을 추가하거나 모델 간 관계(FK, M2M)가 변경된 경우
- 외부 서비스 연동이 추가된 경우 (API 호출, Webhook 등)
- 새로운 파이프라인/워크플로우가 생긴 경우 (예: 업로드 → 추출 → 계산 → 내보내기)
- 기존 아키텍처가 구조적으로 변경된 경우 (앱 분리, 병합, 의존 관계 변경)

**자동 생성하지 않는 경우:**
- 기존 모델에 필드 추가만 한 경우
- 뷰/시리얼라이저의 단순 수정
- 프론트엔드만 변경된 경우
- 버그 수정

**문서 형식** (`docs/structures/{slug}.md`):
```markdown
# {제목}

## 개요
{어떤 구조가 왜 이렇게 설계되었는지 1-2문장}

## 구조도
{서비스/모듈 간 데이터 흐름}
예:
PDF 업로드 → detect_corporations() → Corporation 모델 저장
  → extract_all_forms() → extracted_data JSONField 저장
  → calculate_report() → report_data JSONField 저장
  → export_corporation() → PDF/Excel 파일 생성 → MEDIA_ROOT 저장

## 주요 구성요소
| 구성요소 | 역할 | 파일 |
|---------|------|------|
| ... | ... | ... |

## 설계 결정
- {왜 이 구조를 선택했는지}
- {대안과 비교한 이유}
```

### 7. feature-doc 생성
- `/feature-doc` 스킬을 호출하여 `docs/features/{app_name}.md` 생성/업데이트

## 규칙
- 스펙 문서가 source of truth
- 스펙에 없는 기능을 추가하지 말 것
- 코드 변경 시 반드시 커밋 후 서브에이전트 호출
