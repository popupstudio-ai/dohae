"""
E2E tests for authentication flow (login, register)

Run: source ../bin/activate && python -m pytest e2e_tests/test_auth.py -v
"""
from playwright.sync_api import sync_playwright, expect

from conftest import BASE_URL, TEST_PREFIX


def test_login_page_loads():
    """로그인 페이지 정상 로드"""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(f"{BASE_URL}/login/")
        expect(page.locator("body")).to_be_visible()
        browser.close()


def test_register_page_loads():
    """회원가입 페이지 정상 로드"""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(f"{BASE_URL}/register/")
        expect(page.locator("body")).to_be_visible()
        browser.close()


def test_dashboard_redirects_to_login():
    """비로그인 상태에서 대시보드 접근 시 로그인으로 리다이렉트"""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(f"{BASE_URL}/dashboard/")
        expect(page).to_have_url(f"{BASE_URL}/login/?next=/dashboard/")
        browser.close()
