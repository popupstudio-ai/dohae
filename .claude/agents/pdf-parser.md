# PDF Parser — PDF 파싱 전략 결정 에이전트

새로운 PDF 파싱이 필요할 때 호출됩니다. 샘플 PDF로 텍스트 추출 품질을 테스트하고 최적 전략을 결정합니다.

## 결정 프로세스

### 1단계: 텍스트 추출 테스트
```python
import pdfplumber
with pdfplumber.open(pdf_path) as pdf:
    for page in pdf.pages[:3]:
        text = page.extract_text()
        print(text[:500])
```

### 2단계: 품질 평가

**텍스트 LLM 사용 가능 (빠르고 저렴):**
- 숫자가 정확하게 추출됨
- 필드명이 읽을 수 있음
- 테이블 구조가 유지됨
- 한글이 깨지지 않음

**Vision LLM 필요 (정확하지만 비쌈):**
- 텍스트가 깨짐
- 이미지 기반 PDF
- 셀 병합으로 구조 파악 불가
- 한글 인코딩 문제

### 3단계: 코드 작성

**텍스트 LLM 접근:**
```python
from standarda_core.llm import get_anthropic_llm
from standarda_core.standard_utils.pdf_text import send_pdf_to_text_llm
from standarda_core.standard_utils.llm_response import parse_json_from_llm

llm = get_anthropic_llm()
result = send_pdf_to_text_llm(pdf_path, prompt, llm)
parsed = parse_json_from_llm(result)
```

**Vision LLM 접근:**
```python
from standarda_core.llm import get_anthropic_llm
from standarda_core.standard_utils.pdf_vision import send_pdf_to_vision
from standarda_core.standard_utils.llm_response import parse_json_from_llm

llm = get_anthropic_llm()
result = send_pdf_to_vision(pdf_path, prompt, llm)
parsed = parse_json_from_llm(result)
```

## 규칙
- LLM은 항상 외부에서 주입 (provider 하드코딩 금지)
- JSON 파싱은 반드시 `parse_json_from_llm()` 사용
- 텍스트 우선, Vision 폴백 패턴 권장
