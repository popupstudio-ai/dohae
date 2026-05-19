# Shared Core Package 전략

## 배경

다양한 클라이언트에게 유사한 AI agent 웹 앱을 만들 때, 매번 처음부터 개발하지 않고 공유 코드와 프로젝트 구조를 재사용하기 위한 전략.

## 공유 자산 분류

| 유형 | 예시 | 관리 방식 |
|---|---|---|
| **실행 코드** | `standard_utils/`, 공통 clients | Private Git Repo (pip package) |
| **프로젝트 뼈대** | Django 앱 구조, settings, base templates | Cookiecutter Template Repo |
| **개발 컨벤션** | CLAUDE.md, docs/ | Template + 프로젝트별 확장 |

---

## 1단계: standarda-core (Private pip package)

### 목적

`standard_utils`와 공통 클라이언트 코드를 별도 repo로 분리하여, 모든 프로젝트에서 pip으로 설치/업데이트할 수 있게 한다.

### 패키지 구조

```
standarda-core/                    # https://github.com/popupstudio-ai/standarda-core
├── standarda_core/
│   ├── __init__.py
│   ├── llm.py                    # get_anthropic_llm()
│   ├── standard_utils/
│   │   ├── __init__.py
│   │   ├── pdf_vision.py          # send_pdf_to_vision()
│   │   ├── excel_vision.py        # send_excel_to_vision()
│   │   ├── sheets_text.py         # send_sheet_to_llm()
│   │   └── llm_response.py        # parse_json_from_llm()
│   └── clients/
│       ├── __init__.py
│       ├── auth.py                # GoogleAuthMixin + DEFAULT_SCOPES
│       ├── gmail_client.py        # GmailClient
│       ├── sheets_client.py       # SheetsClient
│       ├── drive_client.py        # DriveClient
│       └── docs_client.py         # DocsClient
├── pyproject.toml
├── README.md
└── CHANGELOG.md
```

### 각 프로젝트에서 설치

```bash
# requirements.txt
standarda-core @ git+https://github.com/popupstudio-ai/standarda-core.git@v0.3.0
```

### 각 프로젝트에서 사용

```python
# 기존
from agent_utils.standard_utils.pdf_vision import send_pdf_to_vision

# 변경 후
from standarda_core.standard_utils.pdf_vision import send_pdf_to_vision
```

### 로컬 개발: Editable Install

프로젝트 작업 중 standarda-core 수정이 필요할 때, 별도 repo를 열어서 컨텍스트 없이 수정하는 것은 비효율적이다.
**Editable install**을 사용하면 프로젝트 내에서 바로 수정하고 테스트할 수 있다.

```bash
# 1. standarda-core를 프로젝트 옆에 clone
/home/ubuntu/
├── standarda-core/          # core repo clone
└── client_abc/src/          # 현재 작업 중인 프로젝트

# 2. 프로젝트 venv에서 editable 모드로 설치
pip install -e /home/ubuntu/standarda-core
```

이렇게 하면 `/home/ubuntu/standarda-core/` 안의 파일을 수정하면 현재 프로젝트에 즉시 반영된다. 별도 install/upgrade 필요 없음.

**개발 워크플로우:**

```
현재 프로젝트에서 작업 중
    → standard_utils 수정이 필요
    → /home/ubuntu/standarda-core/... 파일 직접 수정
    → 현재 프로젝트에서 바로 테스트 (즉시 반영됨)
    → 확인 완료 후 standarda-core repo에 커밋 & 태그
    → 배포 시에는 requirements.txt의 고정 버전 사용
```

**requirements.txt 이원화:**

```bash
# requirements.txt (배포/프로덕션용)
standarda-core @ git+https://github.com/popupstudio-ai/standarda-core.git@v0.3.0

# requirements-dev.txt (로컬 개발용)
-e /home/ubuntu/standarda-core
```

### 버전 관리 & 안정성

Git 태그로 버전 관리: `v0.1.0`, `v0.2.0`, ...

**각 프로젝트는 특정 버전에 고정된다.** standarda-core가 업데이트되더라도, 버전을 명시적으로 올리기 전까지 기존 프로젝트에는 아무 영향이 없다.

```bash
# client_a/requirements.txt
standarda-core @ git+https://...@v0.1.0    # 이 버전에 고정

# client_b/requirements.txt
standarda-core @ git+https://...@v0.2.0   # 다른 버전 사용 가능
```

**업데이트 시나리오:**

```
standarda-core v0.1.0 → v0.2.0 업데이트됨

client_a (v0.1.0 고정) → 영향 없음. 그대로 동작
client_b (v0.1.0 고정) → 영향 없음. 그대로 동작
client_c (새 프로젝트)  → v0.2.0으로 시작
```

각 프로젝트에서 업그레이드 준비가 됐을 때 직접 버전을 올린다:

```bash
# requirements.txt: @v0.1.0 → @v0.2.0 으로 변경
pip install -r requirements.txt
# 테스트 후 배포
```

### standarda-core에 포함할 파일 목록

현재 `agent_utils/standard_utils/` 내 파일들:
- `pdf_vision.py` — PDF를 이미지로 변환 후 Claude Vision API로 파싱
- `excel_vision.py` — Excel을 PDF 변환 후 Vision API로 파싱
- `sheets_text.py` — Google Sheets 데이터를 텍스트로 변환 후 LLM 전송
- `llm_response.py` — LLM 응답에서 JSON 추출

현재 `agent_utils/` 내 공통 클라이언트:
- `gmail_client.py` — Gmail API를 통한 이메일 발송/수신
- `sheets_client.py` — Google Sheets API 읽기/쓰기
- `drive_client.py` — Google Drive API 파일 업로드
- `docs_client.py` — Google Docs API 읽기/쓰기

---

## 2단계: standarda-template (Cookiecutter Template)

### 목적

새 클라이언트 프로젝트를 시작할 때, 검증된 Django 프로젝트 구조를 자동 생성한다.

### Template 구조

```
standarda-template/                # https://github.com/popupstudio-ai/standarda-template
├── cookiecutter.json              # 변수 정의 (프로젝트명, Django 모듈명, DB 등)
├── hooks/
│   └── post_gen_project.py        # SECRET_KEY 자동 생성
└── {{cookiecutter.project_slug}}/
    └── src/                       # Django 소스 코드 (git repo)
        ├── CLAUDE.md              # 공통 컨벤션
        ├── manage.py
        ├── requirements.txt       # standarda-core 포함
        ├── .env.example
        ├── {{cookiecutter.django_project_name}}/  # Django config
        │   ├── settings.py
        │   ├── urls.py
        │   ├── wsgi.py
        │   └── asgi.py
        ├── accounts/              # 공통 앱 뼈대
        ├── emails/
        ├── profiles/
        ├── projects/
        ├── sms/
        ├── utils/
        ├── agent_utils/           # 프로젝트별 agent 로직 (빈 스켈레톤)
        ├── scripts/
        ├── test/
        ├── docs/
        ├── templates/
        └── static/
```

### 새 프로젝트 생성

```bash
cookiecutter git@github.com:popupstudio-ai/standarda-template.git
# → project_name? client_abc
# → 바로 개발 시작
```

### Template에 포함할 것 vs 제외할 것

**포함:**
- Django 프로젝트 설정 (settings, urls, wsgi)
- 공통 앱 뼈대 (accounts, emails, profiles, projects, sms, utils)
- Base templates, static 구조
- CLAUDE.md 공통 섹션
- docs/ 공통 컨벤션 문서

**제외 (각 프로젝트에서 별도 구현):**
- 프로젝트별 도메인 앱 (companies 등)
- 프로젝트별 agent 로직 (agent_utils/ 에 작성)
- 클라이언트별 비즈니스 로직
- 환경 변수 (.env)

---

## 3단계: CLAUDE.md 이원화

### 구조

```markdown
# CLAUDE.md

## 공통 섹션 (standarda-template에서 가져옴)
- PDF 파싱: 반드시 send_pdf_to_vision() 사용
- Excel 파싱: 반드시 send_excel_to_vision() 사용
- LLM JSON 파싱: 반드시 parse_json_from_llm() 사용
- 키워드 매칭 금지
- ...

## 프로젝트별 섹션 (각 프로젝트에서 직접 추가)
- 이 프로젝트만의 특수 로직
- 클라이언트별 비즈니스 규칙
```

---

## 업데이트 전파 흐름

```
standarda-core (v0.2.0 릴리즈)
    ↓ pip install --upgrade
    ├── client_a 프로젝트
    ├── client_b 프로젝트
    └── client_c 프로젝트

standarda-template (구조 업데이트)
    ↓ 새 프로젝트 생성 시 자동 반영
    ↓ 기존 프로젝트는 diff 확인 후 수동 적용
```

---

## 새 프로젝트 시작하기

### 1. 템플릿으로 프로젝트 생성

```bash
# 아무 venv 활성화 (시스템 Python이 아닌 venv에서 실행)
source /home/ubuntu/standarda/bin/activate

pip install cookiecutter                      # 최초 1회만
cd /home/ubuntu
cookiecutter /home/ubuntu/standarda-template  # 로컬에 clone이 있는 경우
# project_name: Client ABC Project
# project_slug: client_abc
# django_project_name: client_abc (기본값: project_slug과 동일)
# db_name: client_abc
# db_user: ubuntu
# db_password: (설정)
# allowed_hosts: localhost,43.200.38.93
# timezone: Asia/Seoul
```

### 2. 가상환경 + 패키지 설치

```bash
deactivate
mkdir client_abc_static_cdn    # static/media 파일 저장 디렉토리
cd client_abc
virtualenv -p python3.11 .    # 프로젝트 루트에 venv 생성
source bin/activate
cd src
pip install -r requirements.txt

# 개발 중 standarda-core 수정이 필요하면 editable install
pip install -e /home/ubuntu/standarda-core
```

### 3. 환경변수 + DB 설정

```bash
# src/ 디렉토리에서 실행
cp .env.example .env
# .env 편집 (OPENAI_API_KEY, ANTHROPIC_API_KEY 등)

createdb client_abc
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 4. 서버 실행

```bash
# src/ 디렉토리에서 실행
python manage.py runserver 0.0.0.0:8000
```

### 5. 프로젝트별 코드 작성

```bash
# 도메인 앱 추가 (companies 등)
python manage.py startapp companies
# settings.py의 INSTALLED_APPS에 추가

# Agent 로직은 agent_utils/에 작성
# agent_utils/document_classifier.py
# agent_utils/revenue_extractor.py

# 공통 유틸은 standarda_core에서 직접 import
from standarda_core.standard_utils.pdf_vision import send_pdf_to_vision
from standarda_core.clients.gmail_client import GmailClient
```

---

## 진행 순서

1. **1단계**: `standard_utils` + 공통 클라이언트를 `standarda-core` repo로 분리 → pip package화 ✅
2. **2단계**: 현재 프로젝트 기반으로 cookiecutter template 생성 ✅
3. **3단계 이후**: template으로 빠르게 시작, 패턴 안정화
