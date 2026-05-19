# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 팀 위키 참조 (중요)

서버 `/home/ubuntu/wiki/` 에 팀 운영 가이드·인프라 정책·워크플로우가 문서화돼 있음. **작업 시작 시 `/home/ubuntu/wiki/README.md` 의 인덱스를 읽고, 현재 작업과 관련된 문서가 있으면 먼저 참조하여 일관된 정책을 따를 것.**

대표 카테고리:
- `onboarding/server-usage.md` — 서버 사용 기본 (Django dev 서버, 권한, sudo, git 요약)
- `infrastructure/` — 서버 환경, 포트 할당, dev 도메인 세팅, sudo 정책, 백업
- `github/` — git 워크플로우, branch protection, SSH 키 등록
- `development/` — standarda-core, 코딩 컨벤션, `/sync-template`
- `claude-code/` — Claude Code 설정 체계

예: 새 포트가 필요하면 `wiki/infrastructure/server-environment.md`의 포트 표에서 빈 포트를 찾고 등록. 새 dev 도메인이 필요하면 `wiki/infrastructure/dev-server-setup.md`의 절차 또는 `/dev` 스킬 사용. 팀원 간 공유 폴더 권한 의문이 있으면 `wiki/infrastructure/home-directory-permissions.md` 참조.

## Project Overview

dohae is a Django-based AI agent platform for business automation tasks. It uses standarda-core for shared utilities (PDF/Excel Vision API parsing, Google API clients).

## Common Commands

All Python commands require activating the virtual environment first:

```bash
# Activate virtual environment
source ../bin/activate

# Run Django development server (port: see below)
# Do NOT use nohup - run directly so output is visible
python manage.py runserver 0.0.0.0:<PORT>

# Run production instance (separate Google account, port: see below)
DOHAE_PRODUCTION=True python manage.py runserver 0.0.0.0:<PORT>

# Run E2E tests (개발 서버 실행 상태에서)
python -m pytest e2e_tests/ -v

# Run database migrations
python manage.py migrate

# Create new migration after model changes
python manage.py makemigrations

# Install new packages
pip install package-name && pip freeze > requirements.txt

# Django shell
python manage.py shell_plus
```

## Architecture

### Django Apps

- `accounts`: User authentication (custom User model)
- `profiles`: User profiles
- `emails`: Email models
- `sms`: SMS functionality
- `projects`: Project management

### External Services

- **standarda-core**: Shared utilities package (PDF/Excel Vision, Google API clients)
    - **설치: git 태그 고정 (`pip install -e` 금지)** — 글로벌 CLAUDE.md 참조
    - `from standarda_core.standard_utils.pdf_vision import send_pdf_to_vision`
    - `from standarda_core.standard_utils.pdf_text import send_pdf_to_text_llm`
    - `from standarda_core.standard_utils.excel_vision import send_excel_to_vision`
    - `from standarda_core.standard_utils.excel_text import send_excel_to_text_llm`
    - `from standarda_core.standard_utils.sheets_text import send_sheet_to_llm`
    - `from standarda_core.standard_utils.llm_response import parse_json_from_llm`
    - `from standarda_core.clients.gmail_client import GmailClient`
    - `from standarda_core.clients.sheets_client import SheetsClient`
    - `from standarda_core.clients.drive_client import DriveClient`
    - `from standarda_core.clients.docs_client import DocsClient`
    - `from standarda_core.llm import get_anthropic_llm`
    - `from standarda_core.llm import get_openai_llm`
    - `from standarda_core.llm import get_google_llm`
- **LLM**: Anthropic Claude, OpenAI, and Google Gemini (configured via env vars, LangSmith tracing 자동 적용)

## Environment Variables

Required in `.env`:

- `OPENAI_API_KEY`: OpenAI API key for LLM
- `OPENAI_MODEL`: Model name (default: gpt-4o-mini)
- `OPENAI_TEMPERATURE`: LLM temperature (default: 0.1)
- `GOOGLE_CREDENTIALS_PATH`: OAuth credentials 파일 경로 (default: credentials/credentials.json)
- `GOOGLE_TOKEN_PATH`: OAuth token 파일 경로 (default: credentials/token.json)

## Google API 사용법

### 인증

OAuth 2.0 Desktop App 방식. `credentials/` 디렉토리에 credentials.json과 token.json이 필요합니다.
초기 셋업은 `docs/google_oauth_setup.md` 참조.

### 클라이언트 사용 패턴

```python
from standarda_core.clients.sheets_client import SheetsClient
from standarda_core.clients.gmail_client import GmailClient
from standarda_core.clients.drive_client import DriveClient
from standarda_core.clients.docs_client import DocsClient

# Sheets — 스프레드시트 읽기/쓰기
client = SheetsClient()
spreadsheet_id = SheetsClient.extract_spreadsheet_id(url)
row_count, col_count = client.get_sheet_size(spreadsheet_id, sheet_name)
col_letter = SheetsClient._column_index_to_letter(col_count - 1)
values = client.get_values(spreadsheet_id, f"'{sheet_name}'!A1:{col_letter}{row_count}")
client.update_values(spreadsheet_id, range_string, [row_data])
client.batch_update_values(spreadsheet_id, updates_list)

# Gmail — 이메일 발송
gmail = GmailClient()
gmail.send_email_with_attachment(
    to_emails=['user@example.com'],
    subject='제목',
    body='본문',
    attachment_path='/path/to/file.xlsx',
)

# Drive — 폴더 생성, 파일 업로드/다운로드
drive = DriveClient()
folder_id = DriveClient.extract_folder_id(folder_url)
result = drive.create_folder('폴더명', parent_folder_id)  # {'folder_id', 'web_view_link'}
drive.upload_file(local_path, folder_id)
drive.download_file(file_id, save_path)

# Docs — 문서 내용 읽기
docs = DocsClient()
content = docs.get_document_content(file_id)  # {'title', 'body_html'}
```

## Frontend Guidelines

- Use vanilla HTML/CSS/JavaScript only (no frameworks)
- Static files go in `static/{css,js,images}/`
- Templates in `templates/`
- Each HTML template should have its own dedicated JS file
- Common JS functions should be extracted to shared modules

### UI Design System

- `static/css/base.css` is the shared design system (shadcn/ui inspired)
- See `docs/ui_guide.md` for full component reference and usage examples
- CSS load order in templates: `style.css` → `base.css` → page-specific CSS
- Use CSS variables from `base.css` (e.g., `hsl(var(--primary))`) instead of hardcoded colors
- Page-specific styles go in separate CSS files (e.g., `static/css/my_page.css`)

### JavaScript Patterns

- See `docs/js_guide.md` for full JS convention reference
- Each page gets its own JS file (e.g., `static/js/my_page.js`)
- Always include CSRF token boilerplate for POST requests
- Always use `escapeHtml()` when inserting dynamic content via `innerHTML`

## Code Patterns

### Error Handling

- Raise exceptions for error conditions, don't add silent fallbacks
- Only catch exceptions when you can meaningfully handle them
- 외부 라이브러리 함수 호출 시 **시그니처를 반드시 확인** — 지원되지 않는 인자 전달로 인한 silent failure 주의

### LLM Calls

- ALWAYS use `standarda_core.llm` -> `get_openai_llm()`, `get_anthropic_llm()`, or `get_google_llm()` for LLM calls
- NEVER instantiate `OpenAI()`, `ChatAnthropic()`, or `ChatGoogleGenerativeAI()` directly — LangSmith tracing이 누락됨
- LangChain 기반이므로 `.invoke(prompt)` → `response.content`로 호출

### PDF/Excel Parsing

- **텍스트 기반** (빠르고 저렴): `send_pdf_to_text_llm()` / `send_excel_to_text_llm()`
- **Vision 기반** (정확하지만 비쌈): `send_pdf_to_vision()` / `send_excel_to_vision()`
- PDF/Excel 파싱 코드 작성 시 `pdf-parser` / `excel-parser` sub-agent를 사용하여 샘플 파일로 텍스트 추출 품질을 먼저 테스트하고, 결과에 따라 text/vision 방식을 선택한다
- **Exception**: When reading fixed-structure data from known column indices (not interpreting document layout), use `openpyxl` directly.
- NEVER use OCR (tesseract/pypdf text extraction) as the primary method for PDF parsing


### Google Sheets Data Parsing

- ALWAYS use `standarda_core.standard_utils.sheets_text` -> `send_sheet_to_llm()` when parsing Google Sheets data with LLM
- **Exception**: When reading fixed-structure data from known column indices (not interpreting document layout), use `SheetsClient.get_values()` directly.

### Google Sheets Range Convention

- NEVER hardcode row or column limits (e.g., `A1:T2000`) — sheet data may exceed the assumed range
- ALWAYS call `SheetsClient.get_sheet_size(spreadsheet_id, sheet_name)` first to get `(row_count, column_count)`, then use that to build the range
- Convert column_count to letter with `SheetsClient._column_index_to_letter(column_count - 1)` (e.g., 20 → `T`)
- Example: `row_count, col_count = client.get_sheet_size(...)` → `f"A1:{col_letter}{row_count}"`

### LLM Response JSON Parsing

- ALWAYS use `standarda_core.standard_utils.llm_response` -> `parse_json_from_llm()` when extracting JSON from LLM responses
- NEVER duplicate the `split('```json')` / `json.loads()` pattern inline

### No Keyword Matching

- NEVER use keyword/substring matching to select, filter, or process text
- Always send the full text to the LLM and let it handle finding relevant information

### Finding Similar Features

When implementing new features, search for similar existing patterns:

- Views: Look at existing `*APIView` classes
- Model creation: See `docs/model_conventions.md`
- Admin registration: See `docs/admin_conventions.md`
- API endpoints: See `docs/api_conventions.md`

## Git Rules

- 코드 변경이 포함된 요청을 완료했을 때 git commit & push 한다
- 여러 파일 수정이 하나의 요청이면 한 커밋으로 묶는다
- 코드 변경이 없는 요청(조회, 확인 등)은 commit하지 않는다
- `/develop` skill로 개발한 경우, 커밋 전에 `spec-verifier` sub-agent를 호출하여 스펙 일치 여부를 검증한다
- 커밋 메시지는 변경 내용을 간결하게 한국어로 작성한다

## Documentation

- `docs/features/` — 기능 문서. `/feature-doc` 스킬 사용, 기존 포맷 따를 것
- `docs/plans/` — 구현 계획. plan 모드 종료 후 반드시 `docs/plans/{slug}.md`에 최종 계획을 복사/저장할 것 (`.claude/plans/`는 세션용이므로 별도 보존 필요)
- `docs/issues/{번호}_{slug}.md` — 버그 수정 문서. 비자명한 버그 수정 시 같은 커밋에 포함 필수. 번호는 기존 이슈 중 가장 큰 번호 + 1. 이슈에서 반복 패턴이 발견되면 CLAUDE.md Code Patterns에 규칙으로 승격한다
- `docs/structures/{slug}.md` — 아키텍처/구조 변경 기록. `/structure-doc` 스킬로 수동 생성 가능
- `docs/guides/{slug}.md` — 고객용 테스트 가이드. `/client-guide` 스킬 사용

### 문서 템플릿

**이슈 문서** (`docs/issues/{번호}_{slug}.md`):
```markdown
# Issue #{번호}: {제목}

## 증상
{사용자가 겪는 현상}

## 원인
{근본 원인 — 코드 레벨}

## 해결
{수정 내용 — 코드 스니펫 포함}

## 수정 커밋
- {커밋해시}: {요약}

## 교훈
{같은 실수를 반복하지 않기 위한 원칙}
```

**구조 문서** (`docs/structures/{slug}.md`):
```markdown
# {구조 이름}

## 개요
{한 문단 요약}

## 구조도
{다이어그램 또는 흐름도}

## 주요 구성요소
| 구성요소 | 역할 | 파일 |
|---------|------|------|

## 설계 결정
{왜 이 구조를 선택했는지}
```

### 자동 문서 생성 규칙

코드 수정 시 (`/develop` 사용 여부와 관계없이) 아래 조건에 해당하면 반드시 관련 문서를 생성/업데이트할 것:

- **새 Django 앱 생성, 모델 간 관계(FK/M2M) 변경, 새 파이프라인/워크플로우 추가, 외부 서비스 연동 추가** → `docs/structures/{slug}.md` 생성
- **새 기능 완성** → `docs/features/{slug}.md` 생성 (`/feature-doc` 사용)
- **비자명한 버그 수정** → `docs/issues/{번호}_{slug}.md` 포함하여 커밋 (hook이 강제)
- **plan 모드 종료 시** → `.claude/plans/`의 계획을 `docs/plans/{slug}.md`에 복사 저장

## Skills & Agents

### 규칙
- Skill과 sub-agent는 반드시 프로젝트 레벨(`.claude/skills/`, `.claude/agents/`)에 만든다
- 글로벌 레벨(`~/.claude/commands/`, `~/.claude/agents/`)에 만들지 않는다
- 새로 추가하거나 변경하면 `/update-skill-agent-list`를 실행하여 `docs/skill_agent_list/`를 업데이트한다

### Skills (슬래시 커맨드)
- `/dev` — Django 개발 서버 시작
- `/develop {app} {task}` — 스펙 기반 구조화 개발
- `/release [version]` — 릴리즈 자동화
- `/client-guide {feature}` — 고객용 테스트 가이드 생성
- `/structure-doc {slug}` — 아키텍처 구조 문서 생성
- `/create-docx` — Word 문서 생성
- `/feature-doc` — 기능 문서 생성
- `/sync-template` — 공통 파일을 standarda-template과 비교/반영
- `/update-skill-agent-list` — Skill/Agent 목록 자동 생성

### Agents (서브에이전트 — 스킬에서 호출)
- `spec-verifier` — 코드 vs 스펙 검증
- `pdf-parser` — PDF 파싱 전략 결정 (텍스트 vs Vision)
- `excel-parser` — Excel 파싱 전략 결정
- `api-tester` — Django API 엔드포인트 테스트

## Initial Setup — Port Assignment

> **이 섹션은 프로젝트 최초 셋업 시 1회만 실행합니다.**
>
> 1. `/home/ubuntu/wiki/infrastructure/server-environment.md`를 읽고 다음 빈 포트 2개(dev, prod)를 확인
> 2. 위의 Common Commands 섹션에서 `<PORT>`를 실제 포트 번호로 교체
> 3. `server-environment.md`에 이 프로젝트의 포트 할당을 추가
> 4. 이 섹션을 삭제

## Project-Specific Instructions

<!-- Add project-specific instructions below this line -->
