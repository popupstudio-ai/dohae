# Google OAuth Token Setup Guide

## 개요

- 프로젝트별 1개 Google 계정 사용 (고객사 계정)
- standarda-core의 `GoogleAuthMixin`이 토큰 로드, 스코프 검증, 자동 갱신을 처리
- 이 문서: 새 프로젝트에서 최초 `token.json`을 생성하는 표준 절차

## Part 1: Google Cloud Console 설정 (프로젝트당 1회)

### 1.1 Google Cloud 프로젝트 생성

1. [Google Cloud Console](https://console.cloud.google.com) 접속
2. 상단 프로젝트 선택 > **새 프로젝트** 클릭
3. 프로젝트 이름 입력 후 생성

### 1.2 API 활성화

**API 및 서비스 > 라이브러리**에서 아래 4개 API를 각각 검색하여 활성화:

- Gmail API
- Google Sheets API
- Google Docs API
- Google Drive API

### 1.3 OAuth 동의 화면 설정

**API 및 서비스 > OAuth 동의 화면**:

1. User Type: **External** 선택 (Google Workspace 사용 시 Internal 가능)
2. 앱 이름, 사용자 지원 이메일 입력
3. **범위(Scopes) 추가** — 아래 5개 스코프 추가:
   - `https://www.googleapis.com/auth/gmail.modify`
   - `https://www.googleapis.com/auth/spreadsheets`
   - `https://www.googleapis.com/auth/documents`
   - `https://www.googleapis.com/auth/drive`
4. **테스트 사용자** — 프로젝트에서 사용할 Google 계정 추가

### 1.4 OAuth Client ID 생성

**API 및 서비스 > 사용자 인증 정보**:

1. **사용자 인증 정보 만들기 > OAuth 클라이언트 ID**
2. 애플리케이션 유형: **데스크톱 앱** (반드시 "데스크톱 앱" 선택)
3. 이름 입력 후 생성
4. **JSON 다운로드** → `credentials.json`으로 저장

## Part 2: 서버에 credentials.json 배포

### 2.1 파일 업로드

```bash
# 로컬 PC에서 실행
scp credentials.json ubuntu@<서버IP>:/home/ubuntu/<project>/src/credentials/credentials.json
```

### 2.2 .env 확인

```env
# 기본값 사용 시 설정 불필요 (아래는 기본값)
GOOGLE_CREDENTIALS_PATH=credentials/credentials.json
GOOGLE_TOKEN_PATH=credentials/token.json
```

## Part 3: 토큰 생성 (리다이렉트 URL 방식)

서버에 브라우저가 없으므로, 로컬 브라우저에서 인증 후 리다이렉트된 URL을 복사하여 코드를 교환한다.
SSH 포트포워딩 불필요.

### 3.1 Step 1: 인증 URL 생성

```bash
# 서버에서 실행
cd /home/ubuntu/<project>/src
source ../venv/bin/activate

python3 << 'PYEOF'
from google_auth_oauthlib.flow import InstalledAppFlow
from standarda_core.clients.auth import DEFAULT_SCOPES

flow = InstalledAppFlow.from_client_secrets_file(
    'credentials/credentials.json', DEFAULT_SCOPES
)
flow.redirect_uri = 'http://localhost:1/callback'

auth_url, state = flow.authorization_url(prompt='consent', access_type='offline')
print('아래 URL을 브라우저에서 열어주세요:')
print()
print(auth_url)
PYEOF
```

### 3.2 Step 2: 브라우저에서 인증

1. 출력된 URL을 **로컬 PC 브라우저**에 붙여넣기
2. 프로젝트에서 사용할 Google 계정으로 로그인
3. "Google hasn't verified this app" 경고 → **Advanced > Go to (앱 이름)** 클릭
4. 모든 권한 허용
5. 브라우저가 **"연결 거부"** 페이지로 이동 (정상)
6. **주소창의 URL 전체를 복사** (예: `http://localhost:1/callback?state=...&code=4/0A...&scope=...`)

### 3.3 Step 3: 코드 교환 및 토큰 저장

복사한 URL에서 `code=` 뒤의 값을 아래 스크립트의 `CODE_HERE`에 붙여넣기:

```bash
python3 << 'PYEOF'
from google_auth_oauthlib.flow import InstalledAppFlow
from standarda_core.clients.auth import DEFAULT_SCOPES

flow = InstalledAppFlow.from_client_secrets_file(
    'credentials/credentials.json', DEFAULT_SCOPES
)
flow.redirect_uri = 'http://localhost:1/callback'

flow.fetch_token(code='CODE_HERE')

creds = flow.credentials
with open('credentials/token.json', 'w') as token:
    token.write(creds.to_json())
print('Token saved to credentials/token.json')
PYEOF
```

### 3.4 인증 검증

```bash
python3 -c "
from standarda_core.clients.sheets_client import SheetsClient
client = SheetsClient()
print('Google auth successful!')
"
```

## Part 4: 토큰 갱신

### 4.1 자동 갱신 (일반적인 경우)

- `GoogleAuthMixin`이 만료된 토큰을 자동으로 refresh
- `token.json`도 자동으로 업데이트됨
- 정상 운영 시 수동 개입 불필요

### 4.2 재발급이 필요한 경우 (Part 3 반복)

- Google 계정 설정에서 토큰 revoke
- Google Cloud Console에서 OAuth 클라이언트 시크릿 변경
- `DEFAULT_SCOPES` 변경 (GoogleAuthMixin이 자동 감지하여 기존 토큰 삭제)
- `credentials.json` 교체 (다른 프로젝트/클라이언트)

### 4.3 Testing → Production 전환 (중요)

OAuth 동의 화면이 **"테스트"** 모드일 때:
- Refresh token이 **7일 후 만료**됨
- 7일마다 토큰 재발급 필요

**해결**: OAuth 동의 화면 > **앱 게시** 클릭
- Production 모드에서는 refresh token이 만료되지 않음 (revoke하지 않는 한)
- 내부용 도구의 경우 Google 심사 없이 게시 가능할 수 있음

## Part 5: 트러블슈팅

### "Access blocked: redirect_uri_mismatch"

- **원인**: OAuth 클라이언트 유형이 "웹 애플리케이션"으로 설정됨
- **해결**: "데스크톱 앱" 타입으로 새 OAuth 클라이언트 생성

### "Access blocked: request is invalid" (OOB 방식)

- **원인**: Google이 OOB(`urn:ietf:wg:oauth:2.0:oob`) 리다이렉트를 더 이상 지원하지 않음
- **해결**: Part 3의 리다이렉트 URL 방식(`http://localhost:1/callback`) 사용

### "Token missing required scopes"

- **원인**: 토큰 생성 후 `DEFAULT_SCOPES`가 변경됨
- **해결**: `credentials/token.json` 삭제 후 Part 3 반복
- 참고: `GoogleAuthMixin`이 스코프 불일치를 자동 감지하여 기존 토큰 삭제

### 7일마다 토큰 만료

- **원인**: OAuth 동의 화면이 "테스트" 모드
- **해결**: Part 4.3 참조 — 앱을 Production으로 게시

## 참조

### 파일 경로 컨벤션

| 파일 | 경로 | Git 추적 |
|------|------|----------|
| credentials.json | `credentials/credentials.json` | X (.gitignore) |
| token.json | `credentials/token.json` | X (.gitignore) |
| 환경변수 | `.env` | X (.gitignore) |

### DEFAULT_SCOPES (standarda_core.clients.auth)

```
gmail.modify
spreadsheets
documents
drive
```
