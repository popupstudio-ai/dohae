# JavaScript 패턴 가이드

Django 프로젝트 페이지용 JavaScript 공통 패턴. `base.css` 디자인 시스템과 함께 사용합니다.

---

## 파일 구조

```
static/js/
└── projects/
    └── my_page.js        ← 페이지당 JS 1개
```

HTML 템플릿에서 body 하단에 로드:

```html
<script src="{% static 'js/projects/my_page.js' %}"></script>
```

---

## 1. CSRF 토큰 (필수 보일러플레이트)

모든 JS 파일 상단에 추가. POST 요청 시 필요합니다.

```javascript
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
```

HTML 템플릿에 `{% csrf_token %}` 필수:

```html
<div class="input-section">
    {% csrf_token %}
    <!-- 입력 필드들 -->
</div>
```

---

## 2. DOM 요소 캐싱

파일 상단에서 자주 사용하는 요소를 변수로 캐싱합니다.

```javascript
// 입력
const summaryUrlInput = document.getElementById('summary-url');
const projectSlug = document.getElementById('project-slug').value;

// 버튼
const checkBtn = document.getElementById('check-btn');

// 프로그레스
const progressSection = document.getElementById('progress-section');
const progressFill = document.getElementById('progress-fill');
const progressText = document.getElementById('progress-text');

// 결과
const resultSummary = document.getElementById('result-summary');
const resultListContainer = document.getElementById('result-list-container');
const resultList = document.getElementById('result-list');

// 이벤트 바인딩
if (checkBtn) {
    checkBtn.addEventListener('click', handleCheck);
}
```

---

## 3. API 호출 (fetch)

```javascript
const response = await fetch(`/api/projects/${projectSlug}/my-endpoint/`, {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrftoken,
    },
    body: JSON.stringify({
        summary_url: summaryUrl
    })
});

const result = await response.json();
```

응답 형식 (서버에서 반환):

```javascript
// 성공
{ "success": true, "results": [...], "processed_count": 10, "skipped_count": 2 }

// 실패
{ "success": false, "error": "에러 메시지" }
```

---

## 4. 메인 함수 전체 구조

대부분의 페이지가 따르는 패턴:

```javascript
async function handleCheck() {
    // 1. 입력 검증
    const summaryUrl = summaryUrlInput.value.trim();
    if (!summaryUrl) {
        alert('URL을 입력해주세요.');
        return;
    }

    // 2. 버튼 비활성화 + 처리 중 표시
    checkBtn.disabled = true;
    checkBtn.classList.add('processing');
    checkBtn.innerHTML = `
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none"
             stroke="currentColor" stroke-width="2" class="spinner">
            <circle cx="12" cy="12" r="10"></circle>
        </svg>
        처리 중...
    `;

    // 3. 프로그레스 표시 + 이전 결과 초기화
    progressSection.style.display = 'block';
    progressFill.style.width = '10%';
    progressText.textContent = '데이터 읽는 중...';
    resultSummary.style.display = 'none';
    resultListContainer.style.display = 'none';
    resultList.innerHTML = '';

    try {
        // 4. API 호출
        progressFill.style.width = '30%';
        progressText.textContent = '처리 중... (시간이 걸릴 수 있습니다)';

        const response = await fetch(`/api/projects/${projectSlug}/my-endpoint/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken,
            },
            body: JSON.stringify({ summary_url: summaryUrl })
        });

        progressFill.style.width = '90%';
        const result = await response.json();
        progressFill.style.width = '100%';

        if (result.success) {
            // 5. 결과 요약 업데이트
            document.getElementById('success-count').textContent = result.success_count;
            document.getElementById('failed-count').textContent = result.failed_count;
            resultSummary.style.display = 'flex';

            // 6. 결과 리스트 렌더링
            renderResults(result.results);

            progressText.textContent = `완료! ${result.success_count}개 성공`;
        } else {
            progressText.textContent = '오류 발생';
            alert('오류: ' + result.error);
        }

    } catch (error) {
        // 7. 에러 처리
        console.error('Error:', error);
        progressText.textContent = '오류 발생';
        alert('처리 중 오류가 발생했습니다: ' + error.message);

    } finally {
        // 8. 버튼 복원 (항상 실행)
        checkBtn.disabled = false;
        checkBtn.classList.remove('processing');
        checkBtn.innerHTML = `
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none"
                 stroke="currentColor" stroke-width="2" stroke-linecap="round"
                 stroke-linejoin="round">
                <path d="M9 11l3 3L22 4"/>
                <path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>
            </svg>
            시작
        `;
    }
}
```

---

## 5. 결과 렌더링

### 기본 패턴

```javascript
function renderResults(results) {
    for (const r of results) {
        const item = document.createElement('div');
        item.className = 'result-item';

        if (r.status === 'success') {
            item.classList.add('success');
            item.innerHTML = `
                <div class="result-company">${escapeHtml(r.company)} (Row ${r.row})</div>
                <div class="result-detail">
                    <span class="symbol circle">&#9675;</span>
                    <span>${escapeHtml(r.message)}</span>
                </div>
            `;
        } else if (r.status === 'skipped') {
            item.classList.add('skipped');
            item.innerHTML = `
                <div class="result-company">${escapeHtml(r.company)} (Row ${r.row})</div>
                <div class="result-detail">
                    <span class="symbol dash">-</span>
                    <span>${escapeHtml(r.reason)}</span>
                </div>
            `;
        } else {
            item.classList.add('not-found');
            item.innerHTML = `
                <div class="result-company">${escapeHtml(r.company)} (Row ${r.row})</div>
                <div class="result-detail">
                    <span class="symbol x">&#10005;</span>
                    <span>${escapeHtml(r.error)}</span>
                </div>
            `;
        }

        resultList.appendChild(item);
    }

    resultListContainer.style.display = 'block';
}
```

### 헬퍼 함수로 분리

결과 항목이 복잡할 때:

```javascript
function renderResults(results) {
    for (const r of results) {
        resultList.appendChild(buildResultItem(r));
    }
    resultListContainer.style.display = 'block';
}

function buildResultItem(r) {
    const item = document.createElement('div');
    item.className = 'result-item';

    if (r.status === 'success') {
        item.classList.add('success');
        item.innerHTML = `
            <div class="result-company">${escapeHtml(r.company)}</div>
            <div class="result-detail">
                <span class="symbol circle">&#9675;</span>
                <span class="value">${escapeHtml(r.value)}</span>
                <span class="result-meta">${escapeHtml(r.filename)}</span>
            </div>
        `;
    }
    // ... 다른 상태 처리 ...

    return item;
}
```

---

## 6. Status Badge 업데이트

회사 리스트 테이블에서 개별 항목의 상태를 변경할 때:

```javascript
function updateStatus(companyId, status, text) {
    const badge = document.getElementById(`status-${companyId}`);
    if (badge) {
        badge.className = `status-badge ${status}`;
        badge.textContent = text;
    }
}

// 사용
updateStatus(id, 'processing', '처리 중');
updateStatus(id, 'success', '완료');
updateStatus(id, 'failed', '실패');
updateStatus(id, 'skipped', '스킵');
```

일괄 업데이트:

```javascript
// 모든 대기 중 배지를 "처리 중"으로 변경
document.querySelectorAll('.status-badge:not(.skipped)').forEach(badge => {
    badge.className = 'status-badge processing';
    badge.textContent = '처리 중';
});

// API 응답 후 개별 업데이트
data.results.forEach(r => {
    updateStatus(r.company_id, r.status === 'success' ? 'success' : 'failed',
                 r.status === 'success' ? '완료' : '실패');
});
```

HTML 템플릿에서:

```html
<div class="company-list-item">
    <span class="col-num">1</span>
    <span class="col-name">회사명</span>
    <span class="status-badge pending" id="status-{{ company.id }}">대기</span>
</div>
```

---

## 7. 프로그레스 바 업데이트

### 단계별 (단일 API 호출)

```javascript
progressSection.style.display = 'block';
progressFill.style.width = '10%';
progressText.textContent = '데이터 읽는 중...';

// API 호출 전
progressFill.style.width = '30%';
progressText.textContent = '처리 중...';

// 응답 받은 후
progressFill.style.width = '90%';
const result = await response.json();
progressFill.style.width = '100%';
progressText.textContent = `완료! ${result.count}개 처리`;
```

### 순차 처리 (여러 항목 루프)

```javascript
let completed = 0;
progressFill.style.width = '0%';
progressText.textContent = `0 / ${items.length} 완료`;

for (const item of items) {
    await processItem(item);
    completed++;
    const pct = (completed / items.length) * 100;
    progressFill.style.width = `${pct}%`;
    progressText.textContent = `${completed} / ${items.length} 완료`;
}
```

---

## 8. 모달

열기/닫기:

```javascript
const modal = document.getElementById('my-modal');
const closeBtn = document.getElementById('close-modal');

// 열기
function openModal(title, content) {
    document.getElementById('modal-title').textContent = title;
    document.getElementById('modal-body').innerHTML = content;
    modal.classList.add('show');
}

// 닫기
function closeModal() {
    modal.classList.remove('show');
}

// 이벤트
closeBtn.addEventListener('click', closeModal);

modal.addEventListener('click', (e) => {
    if (e.target === modal) closeModal();
});

document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && modal.classList.contains('show')) {
        closeModal();
    }
});
```

---

## 9. 입력 검증

```javascript
// 빈 값 체크
const url = urlInput.value.trim();
if (!url) {
    alert('URL을 입력해주세요.');
    return;
}

// URL 형식 체크
function isValidSheetsUrl(url) {
    return url && url.includes('docs.google.com/spreadsheets/d/');
}

// 확인 대화상자 (발송, 삭제 등 위험한 작업 전)
if (!confirm('선택된 항목을 처리하시겠습니까?')) {
    return;
}
```

---

## 10. Select All 체크박스

```javascript
const selectAll = document.getElementById('select-all');
const checkboxes = document.querySelectorAll('.company-checkbox:not(:disabled)');

function updateSelectAllState() {
    const allChecked = Array.from(checkboxes).every(cb => cb.checked);
    const someChecked = Array.from(checkboxes).some(cb => cb.checked);
    selectAll.checked = allChecked;
    selectAll.indeterminate = someChecked && !allChecked;
}

selectAll.addEventListener('change', () => {
    checkboxes.forEach(cb => cb.checked = selectAll.checked);
    updateCount();
});

checkboxes.forEach(cb => {
    cb.addEventListener('change', () => {
        updateSelectAllState();
        updateCount();
    });
});

function getSelectedIds() {
    return Array.from(checkboxes)
        .filter(cb => cb.checked)
        .map(cb => cb.value);
}
```

---

## 11. 순차 API 호출 (Rate Limiting)

Google API 등 rate limit이 있는 서비스 호출 시:

```javascript
function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

let completed = 0;
let successCount = 0;
let failedCount = 0;

for (const item of items) {
    try {
        const result = await processItem(item);
        if (result.success) {
            updateStatus(item.id, 'success', '완료');
            successCount++;
        } else {
            updateStatus(item.id, 'failed', '실패');
            failedCount++;
        }
    } catch (error) {
        console.error(`Error processing ${item.id}:`, error);
        updateStatus(item.id, 'failed', '오류');
        failedCount++;
    }

    completed++;
    progressFill.style.width = `${(completed / items.length) * 100}%`;
    progressText.textContent = `${completed} / ${items.length} 완료`;

    // Rate limit 대기 (마지막 항목 제외)
    if (completed < items.length) {
        await sleep(10000);  // 10초
    }
}
```

---

## 12. 유틸리티 함수

### HTML 이스케이프 (XSS 방지, 필수)

사용자/서버 데이터를 innerHTML에 넣을 때 반드시 사용:

```javascript
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// 사용
item.innerHTML = `<div>${escapeHtml(r.company)}</div>`;
```

### 날짜 포맷

```javascript
function formatDate(date) {
    const y = date.getFullYear();
    const m = String(date.getMonth() + 1).padStart(2, '0');
    const d = String(date.getDate()).padStart(2, '0');
    const h = String(date.getHours()).padStart(2, '0');
    const min = String(date.getMinutes()).padStart(2, '0');
    return `${y}-${m}-${d} ${h}:${min}`;
}
```

---

## 전체 파일 템플릿

새 페이지 JS를 만들 때 이 템플릿에서 시작:

```javascript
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
const projectSlug = document.getElementById('project-slug').value;
const actionBtn = document.getElementById('action-btn');
const urlInput = document.getElementById('summary-url');
const progressSection = document.getElementById('progress-section');
const progressFill = document.getElementById('progress-fill');
const progressText = document.getElementById('progress-text');
const resultSummary = document.getElementById('result-summary');
const resultListContainer = document.getElementById('result-list-container');
const resultList = document.getElementById('result-list');

// Event Listeners
if (actionBtn) {
    actionBtn.addEventListener('click', handleAction);
}

// Utilities
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Main Function
async function handleAction() {
    const url = urlInput.value.trim();
    if (!url) {
        alert('URL을 입력해주세요.');
        return;
    }

    // Disable button
    actionBtn.disabled = true;
    actionBtn.classList.add('processing');
    actionBtn.innerHTML = `
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none"
             stroke="currentColor" stroke-width="2" class="spinner">
            <circle cx="12" cy="12" r="10"></circle>
        </svg>
        처리 중...
    `;

    // Show progress, reset results
    progressSection.style.display = 'block';
    progressFill.style.width = '10%';
    progressText.textContent = '데이터 읽는 중...';
    resultSummary.style.display = 'none';
    resultListContainer.style.display = 'none';
    resultList.innerHTML = '';

    try {
        progressFill.style.width = '30%';
        progressText.textContent = '처리 중...';

        const response = await fetch(`/api/projects/${projectSlug}/my-endpoint/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken,
            },
            body: JSON.stringify({ summary_url: url })
        });

        progressFill.style.width = '90%';
        const result = await response.json();
        progressFill.style.width = '100%';

        if (result.success) {
            // Update summary counts
            document.getElementById('success-count').textContent = result.success_count;
            document.getElementById('failed-count').textContent = result.failed_count;
            resultSummary.style.display = 'flex';

            // Render results
            for (const r of result.results) {
                resultList.appendChild(buildResultItem(r));
            }
            resultListContainer.style.display = 'block';

            progressText.textContent = `완료! ${result.success_count}개 처리`;
        } else {
            progressText.textContent = '오류 발생';
            alert('오류: ' + result.error);
        }

    } catch (error) {
        console.error('Error:', error);
        progressText.textContent = '오류 발생';
        alert('처리 중 오류가 발생했습니다: ' + error.message);

    } finally {
        actionBtn.disabled = false;
        actionBtn.classList.remove('processing');
        actionBtn.innerHTML = `
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none"
                 stroke="currentColor" stroke-width="2" stroke-linecap="round"
                 stroke-linejoin="round">
                <!-- 적절한 아이콘 path -->
            </svg>
            시작
        `;
    }
}

// Result Item Builder
function buildResultItem(r) {
    const item = document.createElement('div');
    item.className = 'result-item';

    if (r.status === 'success') {
        item.classList.add('success');
        item.innerHTML = `
            <div class="result-company">${escapeHtml(r.company)}</div>
            <div class="result-detail">
                <span class="symbol circle">&#9675;</span>
                <span>${escapeHtml(r.message)}</span>
            </div>
        `;
    } else if (r.status === 'skipped') {
        item.classList.add('skipped');
        item.innerHTML = `
            <div class="result-company">${escapeHtml(r.company)}</div>
            <div class="result-detail">
                <span class="symbol dash">-</span>
                <span>${escapeHtml(r.reason)}</span>
            </div>
        `;
    } else {
        item.classList.add('not-found');
        item.innerHTML = `
            <div class="result-company">${escapeHtml(r.company)}</div>
            <div class="result-detail">
                <span class="symbol x">&#10005;</span>
                <span>${escapeHtml(r.error)}</span>
            </div>
        `;
    }

    return item;
}
```
