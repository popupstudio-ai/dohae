// Google Sign-In Callback
async function handleGoogleCallback(response) {
    try {
        const res = await fetch('/api/accounts/google-login/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken'),
            },
            body: JSON.stringify({ credential: response.credential }),
        });

        const result = await res.json();

        if (result.success) {
            window.location.href = '/dashboard/';
        } else {
            const msg = result.message || result.credential?.[0] || 'Google 로그인에 실패했습니다.';
            alert(msg);
        }
    } catch (error) {
        console.error('Google login error:', error);
        alert('Google 로그인 중 오류가 발생했습니다.');
    }
}

// CSRF Token
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === name + '=') {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

const csrftoken = getCookie('csrftoken');

// Utilities
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// DOM Elements
const userIdInput = document.getElementById('user-id');
const sendCodeBtn = document.getElementById('send-code-btn');
const codeGroup = document.getElementById('code-group');
const authCodeInput = document.getElementById('auth-code');
const verifyCodeBtn = document.getElementById('verify-code-btn');
const timerSpan = document.getElementById('timer');
const verifiedBadge = document.getElementById('verified-badge');
const passwordPhase = document.getElementById('password-phase');
const passwordInput = document.getElementById('password');
const passwordConfirmInput = document.getElementById('password-confirm');
const companyNameInput = document.getElementById('company-name');
const registerBtn = document.getElementById('register-btn');

// State
let timerInterval = null;
let verifiedEmail = null;

// Event Listeners
sendCodeBtn.addEventListener('click', handleSendCode);
verifyCodeBtn.addEventListener('click', handleVerifyCode);
registerBtn.addEventListener('click', handleRegister);

// 3분 카운트다운 타이머
function startTimer() {
    let remaining = 180; // 3분
    clearInterval(timerInterval);
    timerSpan.style.display = 'inline';
    updateTimerDisplay(remaining);

    timerInterval = setInterval(function () {
        remaining--;
        updateTimerDisplay(remaining);
        if (remaining <= 0) {
            clearInterval(timerInterval);
            timerSpan.textContent = '(시간 초과)';
            verifyCodeBtn.disabled = true;
        }
    }, 1000);
}

function updateTimerDisplay(seconds) {
    const min = Math.floor(seconds / 60);
    const sec = seconds % 60;
    timerSpan.textContent = '(' + String(min).padStart(2, '0') + ':' + String(sec).padStart(2, '0') + ')';
}

function stopTimer() {
    clearInterval(timerInterval);
    timerSpan.style.display = 'none';
}

// Phase 1-1: 인증코드 발송
async function handleSendCode() {
    const email = userIdInput.value.trim();
    if (!email) {
        alert('이메일을 입력해주세요.');
        return;
    }

    sendCodeBtn.disabled = true;
    sendCodeBtn.textContent = '발송 중...';

    try {
        const response = await fetch('/api/accounts/email-auth/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken,
            },
            body: JSON.stringify({
                email: email,
                user_id: email,
                ui_title: 'user_create',
            })
        });

        const result = await response.json();

        if (result.code === '0' || response.ok) {
            alert('인증코드가 발송되었습니다. 이메일을 확인해주세요.');
            codeGroup.style.display = 'block';
            authCodeInput.focus();
            verifyCodeBtn.disabled = false;
            startTimer();
        } else {
            const msg = result.message || '인증코드 발송에 실패했습니다.';
            alert('오류: ' + msg);
        }
    } catch (error) {
        console.error('Error:', error);
        alert('인증코드 발송 중 오류가 발생했습니다.');
    } finally {
        sendCodeBtn.disabled = false;
        sendCodeBtn.textContent = '인증코드 발송';
    }
}

// Phase 1-2: 인증코드 확인
async function handleVerifyCode() {
    const email = userIdInput.value.trim();
    const authCode = authCodeInput.value.trim();

    if (!authCode) {
        alert('인증코드를 입력해주세요.');
        return;
    }

    verifyCodeBtn.disabled = true;
    verifyCodeBtn.textContent = '확인 중...';

    try {
        const response = await fetch('/api/accounts/email-auth/', {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken,
            },
            body: JSON.stringify({
                email: email,
                user_id: email,
                auth_number: authCode,
                ui_title: 'user_create',
            })
        });

        const result = await response.json();

        if (result.code === '0' || response.ok) {
            // 인증 성공
            stopTimer();
            verifiedEmail = email;

            // 이메일 입력 잠금
            userIdInput.readOnly = true;
            sendCodeBtn.style.display = 'none';

            // 인증코드 입력 숨기기
            codeGroup.style.display = 'none';

            // 인증 완료 배지 표시
            verifiedBadge.style.display = 'inline-flex';

            // 비밀번호 폼 표시
            passwordPhase.style.display = 'block';
            passwordInput.focus();
        } else {
            const msg = result.message || '인증코드가 일치하지 않습니다.';
            alert('오류: ' + msg);
            verifyCodeBtn.disabled = false;
        }
    } catch (error) {
        console.error('Error:', error);
        alert('인증 확인 중 오류가 발생했습니다.');
        verifyCodeBtn.disabled = false;
    } finally {
        verifyCodeBtn.textContent = '인증확인';
    }
}

// Phase 2: 회원가입
async function handleRegister() {
    const password = passwordInput.value.trim();
    const passwordConfirm = passwordConfirmInput.value.trim();
    const companyName = companyNameInput.value.trim();

    if (!password) {
        alert('비밀번호를 입력해주세요.');
        return;
    }

    if (!passwordConfirm) {
        alert('비밀번호 확인을 입력해주세요.');
        return;
    }

    if (password !== passwordConfirm) {
        alert('비밀번호가 일치하지 않습니다.');
        return;
    }

    if (password.length < 8) {
        alert('비밀번호는 8자 이상이어야 합니다.');
        return;
    }

    registerBtn.disabled = true;
    registerBtn.classList.add('processing');
    registerBtn.innerHTML = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="spinner"><circle cx="12" cy="12" r="10"></circle></svg> 가입 처리 중...';

    try {
        const response = await fetch('/api/accounts/register/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken,
            },
            body: JSON.stringify({
                user_id: verifiedEmail,
                password: password,
                password_confirm: passwordConfirm,
                company_name: companyName,
            })
        });

        const result = await response.json();

        if (result.success) {
            alert('회원가입이 완료되었습니다. 로그인 페이지로 이동합니다.');
            window.location.href = '/login/';
        } else {
            const errorMsg = result.message || result.error || '회원가입에 실패했습니다.';
            alert('오류: ' + errorMsg);
        }
    } catch (error) {
        console.error('Error:', error);
        alert('회원가입 중 오류가 발생했습니다.');
    } finally {
        registerBtn.disabled = false;
        registerBtn.classList.remove('processing');
        registerBtn.textContent = '가입하기';
    }
}
