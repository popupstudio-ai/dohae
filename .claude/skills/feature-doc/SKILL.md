---
name: feature-doc
description: Write feature documentation to docs/features/ following the project's standard format. Use when a new feature is implemented and needs documentation.
---

Write feature documentation for $ARGUMENTS.

## Instructions

1. Read the implementation code (views, API views, templates, JS, CSS) for the feature
2. Read existing docs in `docs/features/` to match the format exactly
3. Save the new doc to `docs/features/{feature_name}.md`

## Output Format

Follow the exact section structure used in existing `docs/features/*.md` files:

```
# Feature Name (한국어 기능명)

## Overview
## Page URL
## How It Works
---
## Result Statuses (table: Status | Symbol | Meaning | Condition)
---
## Data Structures
---
## API Endpoint (with full request/response JSON examples)
---
## Processing Flow (numbered steps)
---
## UI Components (Input Section, Progress Section, Result Summary, Result List)
---
## Edge Cases (table: Case | Handling)
---
## Error Handling (table: Error | Cause | Solution)
---
## Files (table: File | Description)
---
## Internal Functions (table: Function | Description)
---
## Dependencies
---
## Why Not Using standard_utils for Parsing (if applicable, explain why direct cell access is used instead of LLM-based parsing)
---
## Example Usage (numbered walkthrough)
---
## Performance Considerations
---
## Related Features (if applicable)
```

## Rules

- Write in English with Korean terms preserved (e.g., "셀러명 (seller name)")
- Use `---` horizontal rules between major sections
- Include full API request/response JSON examples
- Use tables for structured data (column mappings, statuses, edge cases, errors)
- Include column index mappings when Spreadsheet data is involved
- Reference `SheetsClient.get_sheet_size()` convention (never hardcode ranges)
- Mention `standard_utils` usage rationale (Vision API vs direct cell access)
