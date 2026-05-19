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

// DOM Elements
const userIdInput = document.getElementById('user-id');
const passwordInput = document.getElementById('password');
const loginBtn = document.getElementById('login-btn');

// Event Listeners
if (loginBtn) {
    loginBtn.addEventListener('click', handleLogin);
}

// Allow Enter key to submit
document.addEventListener('keydown', function(e) {
    if (e.key === 'Enter') {
        handleLogin();
    }
});

// Main Function
async function handleLogin() {
    // 1. Input validation
    const userId = userIdInput.value.trim();
    const password = passwordInput.value.trim();

    if (!userId) {
        alert('이메일을 입력해주세요.');
        return;
    }

    if (!password) {
        alert('비밀번호를 입력해주세요.');
        return;
    }

    // 2. Disable button + processing state
    loginBtn.disabled = true;
    loginBtn.classList.add('processing');
    loginBtn.innerHTML = `
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none"
             stroke="currentColor" stroke-width="2" class="spinner">
            <circle cx="12" cy="12" r="10"></circle>
        </svg>
        로그인 중...
    `;

    try {
        // 3. API call
        const response = await fetch('/api/accounts/login/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken,
            },
            body: JSON.stringify({
                ui_title: 'user_login',
                user_id: userId,
                password1: password,
            })
        });

        const result = await response.json();

        if (result.code === '0' || result.success) {
            // Redirect to dashboard on success
            window.location.href = '/dashboard/';
        } else {
            const errorMsg = result.message || result.error || '로그인에 실패했습니다. 이메일과 비밀번호를 확인해주세요.';
            alert(errorMsg);
        }

    } catch (error) {
        console.error('Error:', error);
        alert('로그인 중 오류가 발생했습니다: ' + error.message);

    } finally {
        // 4. Restore button
        loginBtn.disabled = false;
        loginBtn.classList.remove('processing');
        loginBtn.textContent = '로그인';
    }
}
