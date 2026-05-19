# Excel Parser — Excel 파싱 전략 결정 에이전트

새로운 Excel 파싱이 필요할 때 호출됩니다. 샘플 Excel로 추출 품질을 테스트하고 최적 전략을 결정합니다.

## 결정 프로세스

### 1단계: 텍스트 추출 테스트
```python
from openpyxl import load_workbook
wb = load_workbook(excel_path, data_only=True)
ws = wb.active
for row in ws.iter_rows(max_row=5, values_only=True):
    print(row)
```

### 2단계: 품질 평가

**텍스트 LLM 사용 가능:**
- 데이터가 정확하게 추출됨
- 헤더가 읽을 수 있음
- 구조가 유지됨
- 한글이 정상

**Vision LLM 필요:**
- 데이터 손상
- 셀 병합으로 구조 깨짐
- 수식이 None으로 반환
- 차트/이미지 데이터 필요

**LLM 불필요 (openpyxl 직접 사용):**
- 컬럼 인덱스가 고정된 정형 데이터
- 단순 값 읽기

### 3단계: 코드 작성

**텍스트 LLM 접근:**
```python
from standarda_core.llm import get_anthropic_llm
from standarda_core.standard_utils.excel_text import send_excel_to_text_llm
from standarda_core.standard_utils.llm_response import parse_json_from_llm

llm = get_anthropic_llm()
result = send_excel_to_text_llm(excel_path, prompt, llm)
parsed = parse_json_from_llm(result)
```

**Vision LLM 접근:**
```python
from standarda_core.llm import get_anthropic_llm
from standarda_core.standard_utils.excel_vision import send_excel_to_vision
from standarda_core.standard_utils.llm_response import parse_json_from_llm

llm = get_anthropic_llm()
result = send_excel_to_vision(excel_path, prompt, llm)
parsed = parse_json_from_llm(result)
```

## 규칙
- 고정 구조 데이터는 `openpyxl` 직접 사용 (LLM 불필요)
- LLM은 항상 외부에서 주입
- JSON 파싱은 반드시 `parse_json_from_llm()` 사용
