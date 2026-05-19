---
name: dev
description: 개발 서버를 시작합니다. 첫 실행이면 포트 할당 + dev 도메인 세팅까지 자동 진행합니다.
user-invocable: true
---

# Django 개발 서버 시작

이 스킬은 두 단계로 작동합니다:

- **첫 실행**: 포트 할당 + dev 도메인(HTTPS) 세팅 + 서버 기동
- **이후 실행**: 서버 기동만

## 사전 컨텍스트

- 서버: `43.200.38.93` (AWS EC2)
- Dev 도메인 패턴: `<project_slug>-dev.popupstudio.ai`
- 포트 범위: 8000-8099 (VPC 내부만, 외부 접근은 Apache HTTPS 경유)
- 위키 참고: `/home/ubuntu/wiki/infrastructure/dev-server-setup.md`
- 자동화 스크립트: `/home/ubuntu/wiki/scripts/setup_dev_domain.sh`

## 실행 절차

### 1. 현재 포트 확인

프로젝트 `CLAUDE.md`의 runserver 예시 줄에서 포트를 읽어옵니다.

```bash
grep -oE "runserver 0.0.0.0:[^ ]+" CLAUDE.md | head -1
```

결과가 `<PORT>` placeholder이면 → **첫 실행 플로우(2~5번)** 수행.
실제 숫자이면 → **바로 6번(서버 기동)** 으로 점프.

### 2. 빈 포트 찾기 (첫 실행 시)

`/home/ubuntu/wiki/infrastructure/server-environment.md`의 포트 할당표에서 사용되지 않은 가장 낮은 번호(8000-8099)를 선택합니다.

```bash
grep -oE "^\| 80[0-9]{2} \|" /home/ubuntu/wiki/infrastructure/server-environment.md | \
    grep -oE "[0-9]+" | sort -u
```

출력 목록과 실제 `ss -tlnp` 결과를 모두 확인해서 둘 다에 없는 가장 낮은 번호를 선택.

### 3. 프로젝트 CLAUDE.md 업데이트 (첫 실행 시)

`<PORT>` 플레이스홀더를 실제 포트로 치환.

```bash
sed -i "s|0.0.0.0:<PORT>|0.0.0.0:${PORT}|g" CLAUDE.md
```

### 4. Dev 도메인 세팅 (첫 실행 시)

사용자에게 확인:
> "이 프로젝트를 `<slug>-dev.popupstudio.ai`로 외부에서 HTTPS 접근 가능하게 세팅할까요? (Y/n)"

기본 Y. `n`이면 skip하고 6번으로.

Y면 아래 스크립트 실행 (sudo 필요 — Apache/certbot):

```bash
sudo /home/ubuntu/wiki/scripts/setup_dev_domain.sh <project_slug> <PORT>
```

스크립트는 자동으로 수행:
- Route53 A 레코드 추가
- Apache vhost 2개 생성 (HTTP→HTTPS redirect + HTTPS→127.0.0.1:PORT 프록시)
- Let's Encrypt 인증서 발급
- `wiki/infrastructure/server-environment.md`에 포트 등록

완료 후 프로젝트 CLAUDE.md에 dev URL 추가 기록 (없으면):

```
## Dev 접속

- Dev URL: https://<slug>-dev.popupstudio.ai
- Port: <PORT>
```

### 4-1. .env의 ALLOWED_HOSTS에 dev 도메인 추가 (첫 실행 시)

`src/.env`의 `ALLOWED_HOSTS` 라인에 새 dev 도메인을 추가합니다.

- 라인이 있으면: `<slug>-dev.popupstudio.ai`를 콤마로 이어서 append
- 라인이 없으면: `ALLOWED_HOSTS=localhost,43.200.38.93,<slug>-dev.popupstudio.ai` 한 줄 추가

이 작업이 빠지면 Django가 `DisallowedHost` 에러를 냅니다 (settings는 env에서 ALLOWED_HOSTS 읽음).

### 5. 메모리에 URL 기록 (첫 실행 시)

`.memory/MEMORY.md` 또는 프로젝트 메모리에 dev URL과 포트를 기록해서 이후 세션에서 참조 가능하게 함.

### 6. 실행 중인 서버 정리 (매 실행)

```bash
pkill -f "runserver 0.0.0.0:${PORT}" || true
```

### 7. 서버 백그라운드 기동 (매 실행)

```bash
source ../bin/activate && python manage.py runserver 0.0.0.0:${PORT}
```

반드시 `run_in_background: true`로 실행. 로그 파일 경로를 사용자에게 안내.

### 8. 확인 메시지

사용자에게:
- 로컬: `http://localhost:<PORT>/`
- Dev URL(세팅했으면): `https://<slug>-dev.popupstudio.ai/`
- 로그 위치

## 주의사항

- sudo 필요한 단계가 있어 비밀번호 프롬프트가 뜰 수 있음
- AWS CLI가 설치되어 있고 `popup-chris` 프로필이 설정되어 있어야 함
- Route53 전파/certbot 발급에 30초~1분 소요될 수 있음
- dev 도메인 세팅 실패 시에도 runserver 기동은 계속 진행 (로컬 접속은 가능)
