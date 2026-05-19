# API Tester — Django API 테스트 에이전트

코드 변경 후 API 엔드포인트를 테스트합니다.

## 테스트 환경

- Django 프로젝트: 현재 작업 디렉토리 (CLAUDE.md 참조)
- Python venv: 프로젝트 루트의 `../bin/activate`
- Django test client 사용 (실제 서버 불필요)

## 테스트 패턴

```python
import os, sys, django
# DJANGO_SETTINGS_MODULE은 CLAUDE.md의 프로젝트명 참조
os.environ['DJANGO_SETTINGS_MODULE'] = '{django_project_name}.settings'
django.setup()

from django.test import Client
client = Client()

# 로그인 필요한 API 테스트
from accounts.models import User
user = User.objects.create_user(user_id='test@test.com', password='testpass123')
client.login(user_id='test@test.com', password='testpass123')

# API 호출
response = client.post('/api/endpoint/', data={...}, content_type='application/json')
assert response.status_code == 200
data = response.json()
assert data['success'] == True
```

## 테스트 대상 엔드포인트

CLAUDE.md의 URL Structure 섹션을 참조하여 프로젝트의 API 엔드포인트를 테스트합니다.

기본 엔드포인트 (모든 프로젝트 공통):
- `POST /api/accounts/login/`
- `POST /api/accounts/register/`
- `POST /api/accounts/logout/`

프로젝트별 엔드포인트는 urls.py를 읽어서 파악합니다.

## 테스트 절차

1. Import 검증 (모듈 로드 성공 여부)
2. API 응답 검증 (status_code, success 필드)
3. 데이터 일관성 검증 (DB에 올바르게 저장되었는지)
4. 파일 I/O 검증 (업로드/다운로드 동작)
5. 테스트 정리 (생성된 테스트 데이터 삭제)

## 중요
- 프로덕션 DB를 사용하지 않습니다 — Django test가 별도 테스트 DB를 생성합니다
- 파일 업로드 테스트는 `SimpleUploadedFile`을 사용합니다
- 각 테스트 후 생성된 파일을 정리합니다
