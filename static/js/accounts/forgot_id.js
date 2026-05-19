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
const emailPhase = document.getElementById('email-phase');
const resultPhase = document.getElementById('result-phase');
const resultUserId = document.getElementById('result-user-id');

// State
let timerInterval = null;

// Event Listeners
sendCodeBtn.addEventListener('click', handleSendCode);
verifyCodeBtn.addEventListener('click', handleVerifyCode);

// 3분 카운트다운 타이머
function startTimer() {
    let remaining = 180;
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
                ui_title: 'id_retrieve',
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
            const msg = result.message || '';
            if (msg.includes('not_exist')) {
                alert('가입된 이메일이 아닙니다.');
            } else {
                alert('인증코드 발송에 실패했습니다.');
            }
        }
    } catch (error) {
        console.error('Error:', error);
        alert('인증코드 발송 중 오류가 발생했습니다.');
    } finally {
        sendCodeBtn.disabled = false;
        sendCodeBtn.textContent = '인증코드 발송';
    }
}

// Phase 1-2: 인증코드 확인 → 아이디 표시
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
                ui_title: 'id_retrieve',
            })
        });

        const result = await response.json();

        if (result.code === '0' || response.ok) {
            // 인증 성공 → 아이디 표시
            stopTimer();

            const userId = (result.data && result.data.user_id) || email;

            // 이메일 입력 숨기고 결과 표시
            emailPhase.style.display = 'none';
            resultPhase.style.display = 'block';
            resultUserId.textContent = escapeHtml(userId);
        } else {
            const msg = result.message || '';
            if (msg.includes('time_limit')) {
                alert('인증번호가 만료되었습니다. 다시 발송해주세요.');
            } else if (msg.includes('not_exist')) {
                alert('잘못된 인증번호입니다.');
            } else {
                alert('인증코드 확인에 실패했습니다.');
            }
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
