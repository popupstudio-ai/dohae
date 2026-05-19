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
const resetBtn = document.getElementById('reset-btn');

// State
let timerInterval = null;
let verifiedEmail = null;

// Event Listeners
sendCodeBtn.addEventListener('click', handleSendCode);
verifyCodeBtn.addEventListener('click', handleVerifyCode);
resetBtn.addEventListener('click', handlePasswordReset);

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
                ui_title: 'pw_reset',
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
                ui_title: 'pw_reset',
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

// Phase 2: 비밀번호 변경
async function handlePasswordReset() {
    const password = passwordInput.value.trim();
    const passwordConfirm = passwordConfirmInput.value.trim();

    if (!password) {
        alert('새 비밀번호를 입력해주세요.');
        return;
    }

    if (!passwordConfirm) {
        alert('새 비밀번호 확인을 입력해주세요.');
        return;
    }

    if (password !== passwordConfirm) {
        alert('비밀번호가 일치하지 않습니다.');
        return;
    }

    // 비밀번호 조건 체크: 8자 이상, 영문+숫자+특수문자
    const passwordRegex = /^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,}$/;
    if (!passwordRegex.test(password)) {
        alert('비밀번호는 영문자, 숫자, 특수문자를 포함하여 8자리 이상 입력해주세요.');
        return;
    }

    resetBtn.disabled = true;
    resetBtn.classList.add('processing');
    resetBtn.innerHTML = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="spinner"><circle cx="12" cy="12" r="10"></circle></svg> 변경 중...';

    try {
        const response = await fetch('/api/accounts/password-reset/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken,
            },
            body: JSON.stringify({
                email: verifiedEmail,
                user_id: verifiedEmail,
                password1: password,
                password2: passwordConfirm,
            })
        });

        const result = await response.json();

        if (result.code === '0' || response.ok) {
            alert('비밀번호가 변경되었습니다. 로그인 페이지로 이동합니다.');
            window.location.href = '/login/';
        } else {
            const msg = result.message || '';
            if (msg.includes('condition_not_met')) {
                alert('비밀번호는 영문자, 숫자, 특수문자를 포함하여 8자리 이상 입력해주세요.');
            } else if (msg.includes('pair_not_match')) {
                alert('비밀번호가 일치하지 않습니다.');
            } else if (msg.includes('not_exist')) {
                alert('회원 정보가 존재하지 않습니다.');
            } else {
                alert('비밀번호 변경에 실패했습니다.');
            }
        }
    } catch (error) {
        console.error('Error:', error);
        alert('비밀번호 변경 중 오류가 발생했습니다.');
    } finally {
        resetBtn.disabled = false;
        resetBtn.classList.remove('processing');
        resetBtn.textContent = '비밀번호 변경';
    }
}
