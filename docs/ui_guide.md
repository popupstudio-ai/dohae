# base.css 디자인 시스템 가이드

shadcn/ui 스타일 기반 Django 프로젝트용 CSS 디자인 시스템.

## 설치

1. `base.css` 파일을 `static/css/` 에 복사
2. HTML 템플릿에 링크 추가:

```html
{% load static %}
<link rel="stylesheet" href="{% static 'css/base.css' %}">
<link rel="stylesheet" href="{% static 'css/my_page.css' %}">  <!-- 페이지별 CSS -->
```

`base.css`가 페이지별 CSS **위에** 와야 합니다.

---

## CSS 변수

모든 컴포넌트는 `:root` CSS 변수를 사용합니다. 색상 커스터마이징 시 변수만 변경하면 됩니다.

```css
:root {
    --background: 0 0% 100%;        /* 페이지 배경 */
    --foreground: 222.2 84% 4.9%;   /* 기본 텍스트 */
    --card: 0 0% 100%;              /* 카드 배경 */
    --card-foreground: 222.2 84% 4.9%;
    --primary: 222.2 47.4% 11.2%;   /* 주요 버튼, 강조 */
    --primary-foreground: 210 40% 98%;
    --secondary: 210 40% 96.1%;     /* 보조 배경 */
    --muted: 210 40% 96.1%;         /* 비활성 배경 */
    --muted-foreground: 215.4 16.3% 46.9%;  /* 보조 텍스트 */
    --border: 214.3 31.8% 91.4%;    /* 테두리 */
    --input: 214.3 31.8% 91.4%;     /* 입력 테두리 */
    --ring: 222.2 84% 4.9%;         /* 포커스 링 */
    --radius: 0.5rem;               /* 기본 border-radius */
    --destructive: 0 84.2% 60.2%;   /* 삭제/경고 */
    --destructive-foreground: 210 40% 98%;
}
```

사용법: `hsl(var(--primary))`, `hsl(var(--muted-foreground))`

---

## 컴포넌트

### 1. Back Button

```html
<a href="/previous-page" class="back-btn">
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor"
         stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M19 12H5M12 19l-7-7 7-7"/>
    </svg>
    Back
</a>
```

---

### 2. Page Header

```html
<div class="page-header">
    <h1>페이지 제목</h1>
    <p>페이지 설명</p>
</div>
```

---

### 3. Buttons

**Primary** - 주요 액션

```html
<button class="btn btn-primary">확인</button>
<button class="btn btn-primary btn-full">전체 너비 버튼</button>
```

**Outline** - 보조 액션

```html
<button class="btn btn-outline">취소</button>
```

**Destructive** - 삭제/위험 액션

```html
<button class="btn btn-destructive">삭제</button>
```

**버튼 + 아이콘**

```html
<button class="btn btn-primary">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor"
         stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <line x1="22" y1="2" x2="11" y2="13"></line>
        <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
    </svg>
    발송
</button>
```

**Processing 상태** (JS에서 클래스 토글)

```html
<button class="btn btn-primary processing" disabled>
    <svg class="spinner" viewBox="0 0 24 24">...</svg>
    처리 중...
</button>
```

---

### 4. Form - Input Section

카드 형태의 입력 영역.

```html
<div class="input-section">
    <div class="input-group">
        <label for="my-input">입력 라벨</label>
        <input type="text" id="my-input" placeholder="값을 입력하세요">
        <p class="input-hint">입력 힌트 텍스트</p>
    </div>

    <div class="input-group">
        <label for="another-input">두 번째 입력</label>
        <input type="text" id="another-input" placeholder="...">
    </div>

    <button class="btn btn-primary btn-full">실행</button>
</div>
```

---

### 5. Form - Form Section + Form Group

`input-section`과 유사하지만 `small` 태그 힌트를 사용.

```html
<div class="form-section">
    <div class="form-group">
        <label for="name">이름</label>
        <input type="text" id="name" placeholder="이름을 입력하세요">
        <small>한글 또는 영문</small>
    </div>
</div>
```

---

### 6. Filter Section

가로 배치 필터 바.

```html
<div class="filter-section">
    <div class="filter-group">
        <label for="status-filter">상태</label>
        <select id="status-filter">
            <option value="all">전체</option>
            <option value="pending">대기</option>
            <option value="success">완료</option>
        </select>
    </div>

    <div class="filter-group">
        <label for="type-filter">유형</label>
        <select id="type-filter">
            <option value="all">전체</option>
            <option value="domestic">국내</option>
            <option value="overseas">해외</option>
        </select>
    </div>

    <button class="btn btn-outline">검색</button>
</div>
```

---

### 7. Progress Bar

초기에 `display: none`으로 숨기고, JS에서 표시.

```html
<div class="progress-section" id="progress-section" style="display: none;">
    <div class="progress-bar">
        <div class="progress-fill" id="progress-fill"></div>
    </div>
    <div class="progress-text" id="progress-text">처리 중...</div>
</div>
```

JS에서 진행률 업데이트:
```javascript
document.getElementById('progress-section').style.display = 'block';
document.getElementById('progress-fill').style.width = '45%';
document.getElementById('progress-text').textContent = '10 / 22 처리 중...';
```

---

### 8. Result Summary

처리 결과 카운트 표시.

```html
<div class="result-summary">
    <div class="summary-item extracted">
        <span class="summary-label">성공</span>
        <span class="summary-value" id="success-count">0</span>
    </div>
    <div class="summary-item failed">
        <span class="summary-label">실패</span>
        <span class="summary-value" id="failed-count">0</span>
    </div>
    <div class="summary-item skipped">
        <span class="summary-label">생략</span>
        <span class="summary-value" id="skipped-count">0</span>
    </div>
</div>
```

`summary-item`에 색상 variant 클래스를 추가합니다. 색상은 **페이지별 CSS**에서 정의:

```css
/* my_page.css */
.summary-item.extracted {
    border-color: hsl(142 76% 70%);
    background: hsl(142 76% 97%);
}
.summary-item.extracted .summary-value {
    color: hsl(142 76% 36%);
}
.summary-item.failed {
    border-color: hsl(0 84% 80%);
    background: hsl(0 84% 97%);
}
.summary-item.failed .summary-value {
    color: hsl(0 84% 50%);
}
```

---

### 9. Result List + Legend

결과 목록과 범례.

```html
<div class="result-list-container">
    <h3>처리 결과</h3>
    <div class="legend">
        <span class="legend-item"><span class="symbol circle">○</span> 성공</span>
        <span class="legend-item"><span class="symbol triangle">△</span> 경고</span>
        <span class="legend-item"><span class="symbol x">✕</span> 실패</span>
        <span class="legend-item"><span class="symbol dash">-</span> 생략</span>
    </div>
    <div class="result-list" id="result-list">
        <!-- JS에서 동적 생성 -->
    </div>
</div>
```

Result item (JS에서 동적 추가):

```html
<div class="result-item success">
    <div class="result-company">회사명</div>
    <div class="result-detail">
        <span class="symbol circle">○</span>
        <span>처리 완료</span>
    </div>
</div>
```

기본 제공 symbol 색상: `.circle` (초록), `.triangle` (노랑), `.x` (빨강), `.dash` (회색), `.sharepoint` (파랑), `.na` (회색)

---

### 10. Status Badge

상태 표시 배지.

```html
<span class="status-badge pending">대기</span>
<span class="status-badge processing">처리중</span>
<span class="status-badge success">완료</span>
<span class="status-badge failed">실패</span>
<span class="status-badge skipped">생략</span>
```

---

### 11. Company List Table

Grid 기반 테이블. `grid-template-columns`는 **페이지별 CSS**에서 정의.

```html
<div class="company-list-container">
    <div class="company-list-header">
        <span class="col-num">#</span>
        <span class="col-name">회사명</span>
        <span>이메일</span>
        <span>상태</span>
    </div>
    <div class="company-list-item">
        <span class="col-num">1</span>
        <span class="col-name">ABC 주식회사</span>
        <span>info@abc.com</span>
        <span class="status-badge success">완료</span>
    </div>
    <div class="company-list-item">
        <span class="col-num">2</span>
        <span class="col-name">XYZ Inc.</span>
        <span>contact@xyz.com</span>
        <span class="status-badge pending">대기</span>
    </div>
</div>
```

**필수** - 페이지별 CSS에서 열 배치 정의:

```css
/* my_page.css */
.company-list-header,
.company-list-item {
    grid-template-columns: 48px 1fr 200px 100px;
}
```

---

### 12. Empty State

데이터가 없을 때 표시.

```html
<div class="empty-state">
    <div class="empty-state-icon">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor"
             stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/>
            <polyline points="13 2 13 9 20 9"/>
        </svg>
    </div>
    <h3>데이터가 없습니다</h3>
    <p>조건에 맞는 항목이 없습니다</p>
</div>
```

---

### 13. Modal

팝업 대화상자. JS에서 `.show` 클래스로 토글.

```html
<div id="my-modal" class="modal">
    <div class="modal-content">
        <div class="modal-header">
            <h2>모달 제목</h2>
            <button class="close-btn" id="close-modal">&times;</button>
        </div>
        <div class="modal-body">
            <p>모달 내용</p>
        </div>
    </div>
</div>
```

JS:
```javascript
// 열기
document.getElementById('my-modal').classList.add('show');
// 닫기
document.getElementById('my-modal').classList.remove('show');
```

---

### 14. Info Section

페이지 하단 안내 영역.

```html
<div class="info-section">
    <h3>안내 사항</h3>
    <p class="info-hint">보조 설명 텍스트</p>
    <ul class="doc-type-list">
        <li><strong>항목 A:</strong> 설명</li>
        <li><strong>항목 B:</strong> 설명</li>
        <li>일반 항목</li>
    </ul>

    <h4>추가 정보</h4>
    <p class="date-info">2025년 2분기</p>
    <ul class="validation-rules">
        <li><strong>규칙 1:</strong> 설명</li>
        <li><strong>규칙 2:</strong> 설명</li>
    </ul>
</div>
```

- `.doc-type-list` — 일반 안내 리스트 (0.875rem)
- `.validation-rules` — 작은 규칙 리스트 (0.8rem)
- `.date-info` — primary 색상 강조 텍스트
- `.info-hint` — 작은 보조 텍스트 (0.75rem, 투명도 80%)

---

### 15. File Link

외부 파일 링크.

```html
<a href="https://..." target="_blank" class="file-link">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor"
         stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>
        <polyline points="15 3 21 3 21 9"/>
        <line x1="10" y1="14" x2="21" y2="3"/>
    </svg>
    파일 보기
</a>
```

---

## 페이지 템플릿 구조

전체 페이지의 기본 구조:

```html
{% load static %}
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>페이지 제목</title>
    <link rel="stylesheet" href="{% static 'css/base.css' %}">
    <link rel="stylesheet" href="{% static 'css/my_page.css' %}">
</head>
<body>
    <div class="my-container">
        <a href="/back" class="back-btn">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                 stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M19 12H5M12 19l-7-7 7-7"/>
            </svg>
            Back
        </a>

        <div class="page-header">
            <h1>페이지 제목</h1>
            <p>설명</p>
        </div>

        <!-- 여기에 컴포넌트 배치 -->
    </div>

    <script src="{% static 'js/my_page.js' %}"></script>
</body>
</html>
```

페이지별 CSS (`my_page.css`):

```css
/* 컨테이너 — max-width는 페이지마다 다를 수 있음 */
.my-container {
    width: 100%;
    max-width: 1000px;
    min-height: 100vh;
    padding: 48px 24px;
    margin: 0 auto;
    position: relative;
}

/* 테이블 grid 열 배치 */
.company-list-header,
.company-list-item {
    grid-template-columns: 48px 1fr 200px 100px;
}

/* 페이지 고유 스타일 */
.my-custom-component { ... }

/* 반응형 */
@media (max-width: 768px) {
    .my-container {
        padding: 24px 16px;
    }
}
```

---

## 반응형

base.css에 768px 이하 기본 반응형 포함:

- `.page-header h1` → 1.5rem
- `.filter-section` → 세로 배치
- `.result-summary` → 세로 배치
- `.legend` → 세로 배치
- `.modal-content` → 95% 너비

페이지별 반응형은 페이지 CSS에서 추가.

---

## 애니메이션

```css
/* 로딩 스피너 */
animation: spin 1s linear infinite;

/* 페이드인 (아래에서 위로) */
animation: fadeIn 0.3s ease;

/* 모달 등장 */
animation: dialogIn 0.2s ease-out;
```
