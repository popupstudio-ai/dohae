---
name: structure-doc
description: 아키텍처/구조 문서를 docs/structures/에 생성합니다
user-invocable: true
argument-hint: "{slug 또는 주제}"
---

# 구조 문서 생성

`/structure-doc {slug}` 형식으로 호출합니다.

## 실행 절차

### 1. 대상 파악
- 인자로 받은 slug 또는 주제와 관련된 코드를 탐색
- 모델, 뷰, 서비스, URL 등의 연결 관계를 파악
- 외부 서비스 연동이 있으면 통신 흐름도 파악

### 2. 기존 문서 확인
- `docs/structures/` 에 관련 문서가 이미 있으면 업데이트
- 없으면 새로 생성

### 3. 문서 작성

`docs/structures/{slug}.md` 에 아래 형식으로 작성합니다:

```markdown
# {제목}

## 개요
{어떤 구조가 왜 이렇게 설계되었는지 1-2문장}

## 구조도
{서비스/모듈 간 데이터 흐름을 텍스트 다이어그램으로}

예:
사용자 → PDF 업로드 (Django FileField)
  → detect_corporations() — pdfplumber 메타데이터 추출
  → Corporation 모델 저장
  → extract_all_forms() — 텍스트LLM 우선, Vision 폴백
  → extracted_data JSONField 저장
  → calculate_report() — 8개 섹션 계산
  → report_data JSONField 저장
  → export_corporation() — WeasyPrint PDF + openpyxl Excel
  → MEDIA_ROOT/tax_report/exports/{slug}/ 저장

## 주요 구성요소

| 구성요소 | 역할 | 파일 |
|---------|------|------|
| {모델/서비스/클라이언트} | {역할} | {파일 경로} |

## 데이터 모델

{모델 간 관계를 설명}
예:
TaxReportJob (1) ←→ (N) Corporation
  - Job: 하나의 처리 세션
  - Corporation: 법인 단위, 추출/계산/내보내기 상태를 각각 관리

## 설계 결정
- {왜 이 구조를 선택했는지}
- {대안과 비교한 이유}
```

### 4. 완료 보고
생성/업데이트된 파일 경로를 사용자에게 보고합니다.

## 규칙
- 코드에서 읽을 수 있는 것(함수 시그니처, 필드 목록)을 나열하지 말 것
- **코드만으로는 파악하기 어려운 것**에 집중: 왜 이렇게 설계했는지, 데이터가 어떻게 흘러가는지, 서비스 간 어떻게 연결되는지
- 구조도는 텍스트 기반 다이어그램으로 (Mermaid나 ASCII)
- 한국어로 작성
