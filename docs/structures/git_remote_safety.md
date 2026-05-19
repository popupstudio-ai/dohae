# Git Remote 안전장치

## 배경

standarda-template에서 프로젝트를 생성할 때 git remote가 잘못 설정되면, 다른 프로젝트의 remote로 push/pull하여 코드가 유실될 수 있다.

실제 사례: wooha 프로젝트의 remote가 expert repo를 가리키고 있어서 `git pull --rebase` → `git reset --hard origin/master` 과정에서 wooha 고유 코드가 전부 유실됨 (2026-03-12).

## 구조

### 프로젝트 생성 시 자동 설정

`cookiecutter.json`에 `github_repo` 변수가 있어 프로젝트 생성 시 GitHub repo를 지정한다.

```
cookiecutter standarda-template
> github_repo: popupstudio-ai/my_project
```

`post_gen_project.py`가 자동으로:
1. `git init` 실행
2. `git remote add origin https://github.com/{github_repo}.git` 설정
3. `.git/hooks/pre-push` hook 생성

### pre-push hook

잘못된 remote로 push를 시도하면 차단한다.

```sh
#!/bin/sh
EXPECTED_REPO="popupstudio-ai/my_project"

if echo "$url" | grep -qv "$EXPECTED_REPO"; then
    echo "ERROR: Pushing to unexpected remote!"
    exit 1
fi
```

### 기존 프로젝트에 수동 적용

이미 생성된 프로젝트에는 직접 hook을 추가한다:

```bash
# 1. remote 확인
git remote -v

# 2. pre-push hook 생성
cat > .git/hooks/pre-push << 'EOF'
#!/bin/sh
EXPECTED_REPO="popupstudio-ai/프로젝트명"
remote="$1"
url="$2"
if echo "$url" | grep -qv "$EXPECTED_REPO"; then
    echo "ERROR: Pushing to unexpected remote!"
    echo "  Remote URL: $url"
    echo "  Expected repo: $EXPECTED_REPO"
    echo "  Fix with: git remote set-url origin https://github.com/$EXPECTED_REPO.git"
    exit 1
fi
EOF
chmod +x .git/hooks/pre-push
```
