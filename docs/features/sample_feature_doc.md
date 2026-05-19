# Project Revenue Check (총괄표 작성 - 손익계산서 파일)

## Overview

This feature extracts three financial metrics — 매출액 (revenue), 영업이익 (operating profit), and 당기순이익 (net income) — from income statement files in each company's Google Drive folder and writes them to columns AQ, AW, and BC of the 총괄표 (summary) spreadsheet. It uses LLM to classify files, validate dates, and extract values from the document content.

## Page URL

**URL:** `/projects/{slug}/revenue-check/`

## How It Works

1. User navigates to the revenue check page for a specific project
2. User enters the 영업보고회 총괄표 스프레드시트 URL
3. User clicks "손익계산서 추출 시작" button
4. System performs the following operations:
   - Reads from 총괄표: company names (Column G), Drive folder URLs (Column T), document check statuses (Columns AB, AC), and existing values (Columns AQ, AW, BC)
   - **Skips 해외 companies** (only processes 국내 and 한국 대표 from Column P)
   - **Skips companies that already have values in ALL three columns (AQ, AW, BC)**
   - **Skips companies where Column AB and AC are not both ○** (financial statements not properly submitted)
   - Skips companies without a Drive folder URL in Column T
   - For remaining companies:
     - Lists files with metadata from Google Drive folder
     - Uses LLM to classify files and find income statement candidates
     - Sorts candidates by modification date (latest first)
     - Downloads each candidate and validates the date against the project quarter
     - For the first date-matched file, sends to Claude Vision API to find 매출액, 영업이익, 당기순이익
     - Writes extracted values to Columns AQ, AW, BC (skips null values)
5. Results are displayed showing extraction status per company

---

## Result Statuses

| Status | Symbol | Meaning | Condition |
|--------|--------|---------|-----------|
| `extracted` | ○ (circle) | Values extracted | Income statement found, date matches, at least revenue extracted |
| `skipped` | - (dash) | Skipped | 해외 company, all three columns already have values, or AB/AC not both ○ |
| `not_found` | ✕ (x) | No file | No income statement file found in Drive folder |
| `date_mismatch` | △ (triangle) | Wrong date | Income statement found but date doesn't match project quarter |
| `extraction_failed` | △ (triangle) | Extraction failed | File found and date matches, but values could not be extracted |
| `error` | ✕ (x) | Error | No folder URL, or processing error |

---

## Spreadsheet Format

### 총괄표 (Spreadsheet)

| Column | Content |
|--------|---------|
| G | Company names (starting from row 2) |
| P | Company category (국내, 한국 대표, 해외) — only 국내 and 한국 대표 are processed |
| T | Google Drive folder URL |
| AB | 재무상태표 status (from document check; must be ○ to process) |
| AC | 손익계산서 status (from document check; must be ○ to process) |
| AQ | 매출액 (Revenue) — written by this feature |
| AW | 영업이익 (Operating Profit) — written by this feature |
| BC | 당기순이익 (Net Income) — written by this feature |

**Note:** Row 1 is assumed to be the header row. The range `G:BC` is read in a single API call.

**Column index mapping (0-indexed from G):**
- Column P = index 9
- Column T = index 13
- Column AB = index 21
- Column AC = index 22
- Column AQ = index 36
- Column AW = index 42
- Column BC = index 48

**Column index mapping (0-indexed from A, for writing):**
- Column AQ = 42
- Column AW = 48
- Column BC = 54

---

## Income Statement File Detection

### File Classification

Files are classified using LLM (`classify_document_with_llm_only`). The following document types map to income statement candidates:

| Classification | Example Filename | Used As |
|---------------|------------------|---------|
| `income_statement` | 손익계산서.pdf, PL.xlsx | Direct match |
| `financial_statements` | 재무제표.pdf, 결산자료.xlsx | Maps to both `balance_sheet` and `income_statement` |
| `balance_sheet` | 재무상태표.pdf, BS.xlsx | Also maps to `income_statement`* |

*When only one financial statement type is found, the system assumes the file contains both (common in Korean financial reporting).

### File Selection Order

When multiple income statement candidates exist:
1. Files are sorted by `modifiedTime` descending (latest first)
2. ZIP files are skipped
3. Each candidate is downloaded, date-validated, then used for extraction
4. The first file with a matching date and successful extraction wins

---

## Date Validation

The extracted document date must match the project's quarter-end month exactly:

| Project Quarter | Required Month |
|----------------|----------------|
| Q1 | March (3월) |
| Q2 | June (6월) |
| Q3 | September (9월) |
| Q4 | December (12월) |

Date extraction uses `extract_document_date_with_llm()` from `document_classifier.py`, which supports:
- Korean financial statement date formats ("제 N기 YYYY년 MM월 DD일 현재/까지")
- Excel date ranges ("YYYY-MM-DD ~ YYYY-MM-DD")
- English date formats ("For the period ended December 31, 2025")
- OCR fallback for image-based PDFs

---

## Income Statement Extraction

### How It Works

Both PDF and Excel files are processed via Claude Vision API — documents are converted to images and sent directly to the LLM, which reads the visual layout and extracts all three metrics in a single call.

**PDF files** — `extract_revenue_from_pdf()` in `revenue_extractor.py`:
1. Converts PDF pages to images and sends them to Claude Vision API via `send_pdf_to_vision()`
2. Vision API reads the document images directly and extracts 매출액, 영업이익, 당기순이익
3. Response is parsed with `parse_json_from_llm()`
4. Returns numeric values as written in the document (no unit conversion)

**Excel files** — `extract_revenue_from_excel()` in `revenue_extractor.py`:
1. Converts Excel to PDF and sends to Vision API via `send_excel_to_vision()` from `excel_vision.py`
2. Internally: LibreOffice headless converts to PDF, then delegates to `send_pdf_to_vision()`
3. Temp PDF is cleaned up after extraction

### Extracted Metrics

| Metric | Korean Names | English Names | Location in P&L |
|--------|-------------|---------------|-----------------|
| 매출액 | 매출액, 영업수익, 매출 | Revenue, Sales, Total Sales | Top (Section I) |
| 영업이익 | 영업이익, 영업손실 | Operating Income, Operating Profit/Loss | Middle (Section V) |
| 당기순이익 | 당기순이익, 당기순손실 | Net Income, Net Profit/Loss | Bottom (Section X) |

### Value Format

- Values are written exactly as found in the document
- No unit annotation (천원, 백만원, etc.) is appended
- Commas are preserved if present in the document (e.g., "1,234,567")
- Decimal points are preserved for foreign currency amounts (e.g., "1,575,340.15")
- Negative values include the minus sign
- Null values (metric not found) are not written to the spreadsheet

### Success Criteria

Extraction is considered successful if at least 매출액 (revenue) is found. 영업이익 and 당기순이익 may be null if the document doesn't contain them — only non-null values are written to the spreadsheet.

### Supported Document Formats

| Format | Extraction Method | Notes |
|--------|------------------|-------|
| PDF | `send_pdf_to_vision()` (Claude Vision API) | Up to 10 pages |
| Excel (.xlsx, .xls) | `send_excel_to_vision()` (LibreOffice → PDF → Vision API) | Converted to PDF first |

---

## API Endpoint

### Extract Income Statement Values and Update 총괄표

**URL:** `POST /api/projects/{slug}/revenue-check/`

**Request Body:**
```json
{
    "summary_url": "https://docs.google.com/spreadsheets/d/1abc.../edit"
}
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `summary_url` | string | 총괄표 spreadsheet URL (contains company names in Column G, Drive folder URLs in Column T) |

**Response (Success):**
```json
{
    "success": true,
    "total_count": 50,
    "processed_count": 30,
    "skipped_count": 15,
    "extracted_count": 25,
    "failed_count": 5,
    "results": [
        {
            "company": "위트벤처빌더",
            "row": 2,
            "status": "extracted",
            "revenue": "69500",
            "operating_profit": "-51,820",
            "net_income": "-51,820",
            "filename": "251231 Wit Venture Builder_BSPL.xlsx",
            "period": "2025년 1월 1일 ~ 2025년 12월 31일"
        },
        {
            "company": "팜스킨",
            "row": 3,
            "status": "skipped",
            "reason": "AQ/AW/BC열에 이미 값이 있음"
        },
        {
            "company": "테스트컴퍼니",
            "row": 4,
            "status": "skipped",
            "reason": "재무제표 미제출 (AB/AC열 미확인)"
        },
        {
            "company": "스타트업A",
            "row": 4,
            "status": "not_found",
            "reason": "손익계산서 파일 없음"
        },
        {
            "company": "스타트업B",
            "row": 5,
            "status": "date_mismatch",
            "reason": "날짜 불일치: 2024/12 (251231_재무제표.pdf)"
        },
        {
            "company": "스타트업C",
            "row": 6,
            "status": "extraction_failed",
            "reason": "손익계산서 추출 실패"
        },
        {
            "company": "스타트업D",
            "row": 7,
            "status": "error",
            "reason": "Drive 폴더 URL 없음 (Column T 비어있음)"
        }
    ]
}
```

**Response (Error):**
```json
{
    "success": false,
    "error": "총괄표 스프레드시트 URL이 필요합니다."
}
```

---

## Processing Flow

1. **Read 총괄표 Spreadsheet** (range `G:BC`):
   - Get company names from Column G (starting row 2)
   - Get Drive folder URLs from Column T
   - Get document check statuses from Columns AB (재무상태표) and AC (손익계산서)
   - Get existing values from Columns AQ (매출액), AW (영업이익), BC (당기순이익)
   - Track row numbers for updates

2. **For Each Company**:
   - Skip if Column P is not 국내 or 한국 대표 (해외 companies skipped)
   - Skip if Columns AQ, AW, and BC all already have values
   - Skip if Columns AB and AC are not both ○ (financial statements not properly submitted)
   - Skip if no Drive folder URL in Column T
   - List files with metadata using `DriveClient.list_files_in_folder_with_metadata()`

3. **Classify Files** (once per company):
   - Use LLM to classify each file in the folder
   - Build mapping: `{doc_type: [list of filenames]}`
   - Handle combined financial statements (same logic as document check)

4. **Find Income Statement**:
   - Get `income_statement` candidates from classification map
   - Sort by `modifiedTime` descending
   - For each candidate (skipping ZIP files):
     - Download to temp file
     - Extract date using `extract_document_date_with_llm()`
     - Validate date matches project quarter
     - If date matches and PDF: call `extract_revenue_from_pdf()` (Vision API)
     - If date matches and Excel: call `extract_revenue_from_excel()` (`send_excel_to_vision()` → Vision API)
     - If extraction successful (at least revenue found): record result, break
     - Clean up temp file

5. **Batch Update 총괄표**:
   - Write values to Columns AQ, AW, BC (skip null values)
   - Updates happen every 5 companies for real-time progress
   - Final batch update for remaining companies

---

## LLM Functions

This feature uses Claude (Anthropic) for file classification, date extraction, and income statement extraction.

**Environment Variables Required:**
- `ANTHROPIC_API_KEY`: Anthropic API key
- `ANTHROPIC_MODEL`: Model name (default: `claude-sonnet-4-20250514`)
- `ANTHROPIC_TEMPERATURE`: Temperature (default: `0.1`)

### extract_revenue_from_pdf()

Extracts 매출액, 영업이익, 당기순이익 from PDF income statements using Claude Vision API (sends PDF pages as images).

```python
from agent_utils.revenue_extractor import extract_revenue_from_pdf

result = extract_revenue_from_pdf(pdf_path, target_year=2025, target_month=12)
# Returns:
# {
#     'success': True,
#     'revenue': '1,192,618,281',
#     'operating_profit': '-688,999,882',
#     'net_income': '-599,421,781',
#     'period': '2025년 01월 01일 ~ 2025년 12월 31일',
#     'reasoning': '손익계산서에서 매출액, 영업손실, 당기순손실 추출'
# }
```

### extract_revenue_from_excel()

Extracts 매출액, 영업이익, 당기순이익 from Excel income statements. Uses `send_excel_to_vision()` (LibreOffice → PDF → Vision API).

```python
from agent_utils.revenue_extractor import extract_revenue_from_excel

result = extract_revenue_from_excel(excel_path, target_year=2025, target_month=12)
# Same return format as extract_revenue_from_pdf()
```

### classify_document_with_llm_only()

Classifies documents by filename. Shared with document check feature.

### extract_document_date_with_llm()

Extracts dates from documents. Shared with document check feature.

---

## UI Components

### Input Section

- **총괄표 URL Input**: Text field for spreadsheet URL
- **Hint**: "Column G: 회사명, Column T: Google Drive 폴더 링크, Column AQ: 매출액, AW: 영업이익, BC: 당기순이익 (Row 2부터)"
- **Button**: "손익계산서 추출 시작"

### Progress Section

- Progress bar showing extraction status
- Status text (e.g., "손익계산서 항목 추출 중... (LLM 분석 중, 시간이 걸릴 수 있습니다)")

### Result Summary

| Card | Color | Description |
|------|-------|-------------|
| 추출 완료 | Green | Companies with successfully extracted values |
| 추출 실패 | Red | Companies where extraction failed |
| 생략 | Gray | Companies skipped (all three columns already have values) |

### Legend

- ○ = 추출 완료
- △ = 날짜 불일치 / 추출 실패
- ✕ = 파일 없음
- \- = 생략 (이미 값 있음)

### Result List

Shows detailed results per company:
- **Extracted**: Green border, all three values displayed (매출액, 영업이익, 당기순이익), filename and period shown
- **Skipped**: Gray background with reason
- **Not found**: Red border with reason
- **Date mismatch**: Yellow border with found dates
- **Extraction failed**: Yellow border with reason

### Info Section

- Description of the extraction process
- Project year/quarter information

---

## Edge Cases

| Case | Handling |
|------|----------|
| No income statement file | Status: `not_found` |
| Date mismatch on all files | Status: `date_mismatch` with all found dates listed |
| Image-based PDF | Handled natively by Vision API (no OCR needed) |
| Spaced-out character PDF | Handled natively by Vision API (reads images directly) |
| Korean + English documents | LLM prompt handles both languages |
| Multiple matching files | Sorted by modifiedTime, latest first |
| Combined 재무제표 file | `_classify_all_files()` maps to `income_statement` |
| ZIP files | Skipped during processing |
| No folder URL | Status: `error` with reason |
| All three columns already have values | Status: `skipped` (no processing) |
| AB/AC not both ○ | Status: `skipped` (financial statements not properly submitted) |
| Unit variations (천원, 백만원, 원) | Values returned as-is from document (no conversion) |
| Revenue found but 영업이익/당기순이익 null | Still successful; only non-null values written |
| 영업손실/당기순손실 (losses) | Returned with minus sign |

---

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| "총괄표 스프레드시트 URL이 필요합니다" | Missing summary URL | Provide 총괄표 URL |
| "Drive 폴더 URL 없음 (Column T 비어있음)" | No folder URL for company | Add folder URL to Column T |
| "손익계산서 파일 없음" | No income statement in Drive folder | Upload income statement to folder |
| "날짜 불일치" | Document date doesn't match project quarter | Upload correct dated document |
| "손익계산서 추출 실패" | Vision API couldn't find values in document | Check document format manually |
| "Excel → PDF 변환 실패" | LibreOffice conversion failed | Check LibreOffice installation and file format |

---

## Files

| File | Description |
|------|-------------|
| `projects/views.py` | `ProjectRevenueCheckView` - page view |
| `projects/api/views.py` | `ProjectRevenueCheckAPIView` - API endpoint |
| `agent_utils/revenue_extractor.py` | `extract_revenue_from_pdf()`, `extract_revenue_from_excel()` - Vision API extraction (매출액, 영업이익, 당기순이익) |
| `agent_utils/standard_utils/pdf_vision.py` | `send_pdf_to_vision()` - sends PDF pages as images to Claude Vision API |
| `agent_utils/standard_utils/excel_vision.py` | `send_excel_to_vision()` - converts Excel to PDF, then sends to Vision API |
| `agent_utils/standard_utils/llm_response.py` | `parse_json_from_llm()` - parses JSON from LLM responses |
| `agent_utils/document_classifier.py` | `classify_document_with_llm_only`, `extract_document_date_with_llm` |
| `agent_utils/drive_client.py` | `DriveClient.list_files_in_folder_with_metadata()` |
| `agent_utils/sheets_client.py` | `SheetsClient` - reads/writes spreadsheet data |
| `templates/projects/project_revenue_check.html` | Page template |
| `static/js/projects/project_revenue_check.js` | Client-side logic |
| `static/css/projects/project_revenue_check.css` | Page styles |

---

## Example Usage

1. Navigate to `/projects/2025-4q/revenue-check/`
2. Enter 총괄표 URL: `https://docs.google.com/spreadsheets/d/1abc.../edit`
3. Click "손익계산서 추출 시작"
4. Wait for processing (may take time due to LLM calls for each company)
5. View results:
   - Summary shows extracted/failed/skipped counts
   - Result list shows each company's 매출액, 영업이익, 당기순이익 or failure reason
6. Check 총괄표 spreadsheet to verify Columns AQ, AW, BC are updated
7. Re-run: companies with all three columns filled will be skipped automatically

---

## Performance Considerations

- **LLM Calls Per Company**: Up to 3 (classify files, extract date, extract income statement values)
- **File Downloads**: Only income statement files are downloaded; other document types are ignored
- **Batch Updates**: Spreadsheet updates every 5 companies for real-time progress
- **PDF Extraction**: Uses Vision API (`send_pdf_to_vision()`) — PDF pages converted to images (up to 10 pages), sent directly to Claude Vision
- **Excel Extraction**: Uses `send_excel_to_vision()` — converted to PDF via LibreOffice headless, then same Vision API path as PDF. Conversion adds a few seconds per file.
- **Single LLM Call**: All three metrics (매출액, 영업이익, 당기순이익) are extracted in a single Vision API call per document

---

## Related Features

- **Project Document Check** (`/projects/{slug}/document-check/`): Checks document existence and dates, updates columns AB-AF
- **Project Financials Check** (`/projects/{slug}/financials-check/`): Validates financial data in company spreadsheets
- **Project Detail** (`/projects/{slug}/detail/`): Main menu with all project features
