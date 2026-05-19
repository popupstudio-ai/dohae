"""
E2E 테스트 공통 설정

실행: source ../bin/activate && python -m pytest e2e_tests/ -v
사전 조건: 개발 서버가 실행 중이어야 합니다
"""

BASE_URL = "http://localhost:<PORT>"  # CLAUDE.md 포트 할당 후 교체

# 테스트 데이터 접두사 — 정리 시 이 접두사로 검색
TEST_PREFIX = "E2E테스트"
