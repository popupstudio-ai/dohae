"""Word(.docx) 문서 생성 유틸리티.

python-docx 기반으로 Word 문서를 생성하며,
콘텐츠 컨트롤(sdt) 서식을 자동 제거합니다.
"""

from pathlib import Path
from typing import Optional

from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml


# Phase 박스 색상 프리셋
_PHASE_COLORS = {
    "green": {
        "border": "4CAF50",
        "header_bg": "E8F5E9",
        "text": RGBColor(0x2E, 0x7D, 0x32),
    },
    "orange": {
        "border": "FF9800",
        "header_bg": "FFF3E0",
        "text": RGBColor(0xE6, 0x51, 0x00),
    },
    "blue": {
        "border": "2196F3",
        "header_bg": "E3F2FD",
        "text": RGBColor(0x15, 0x65, 0xC0),
    },
    "purple": {
        "border": "9C27B0",
        "header_bg": "F3E5F5",
        "text": RGBColor(0x6A, 0x1B, 0x9A),
    },
}


def create_docx(
    title: str,
    sections: list[dict],
    output_path: str,
    subtitle: Optional[str] = None,
) -> str:
    """Word 문서를 생성합니다.

    Args:
        title: 문서 제목
        sections: 섹션 리스트. 각 섹션은 dict:
            - heading (str): 섹션 제목
            - level (int): 제목 레벨 (1 or 2, 기본 1)
            - paragraphs (list[str]): 본문 텍스트 리스트 (선택)
            - bullets (list[str]): 불릿 리스트 (선택)
            - numbered (list[str]): 번호 리스트 (선택)
            - bold_items (list[tuple[str,str]]): (굵은제목, 설명) 쌍 (선택)
            - table (dict): 테이블 (선택)
                - headers (list[str]): 헤더 리스트
                - rows (list[list[str]]): 행 데이터
                - col_widths (list[float]): 컬럼 너비(cm) (선택)
                - center_cols (list[int]): 가운데 정렬할 컬럼 인덱스 (선택)
                - bold_cols (list[int]): 굵게 표시할 컬럼 인덱스 (선택)
            - phase_box (dict): Phase 박스 (선택)
                - title (str): Phase 제목
                - items (list[str]): 항목 리스트
                - color (str): 색상 ("green", "orange", "blue", "purple")
        output_path: 저장 경로 (.docx)
        subtitle: 제목 아래 부제목/정보 텍스트 (선택)

    Returns:
        저장된 파일의 절대 경로
    """
    doc = Document()

    # 기본 스타일
    style = doc.styles["Normal"]
    style.font.name = "맑은 고딕"
    style.font.size = Pt(10.5)

    # 제목
    h = doc.add_heading(title, level=0)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in h.runs:
        run.font.color.rgb = RGBColor(0, 0, 0)

    # 부제목
    if subtitle:
        info = doc.add_paragraph()
        info.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r = info.add_run(subtitle)
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(100, 100, 100)

    # 섹션 렌더링
    for section in sections:
        level = section.get("level", 1)
        heading = section.get("heading", "")

        if heading:
            sh = doc.add_heading(heading, level=level)
            for run in sh.runs:
                run.font.color.rgb = RGBColor(0, 0, 0)

        # 본문 텍스트
        for text in section.get("paragraphs", []):
            doc.add_paragraph(text)

        # 굵은제목 + 설명 쌍
        for bold_title, desc in section.get("bold_items", []):
            p = doc.add_paragraph()
            r = p.add_run(f"{bold_title}: ")
            r.bold = True
            p.add_run(desc)

        # 불릿 리스트
        for item in section.get("bullets", []):
            doc.add_paragraph(item, style="List Bullet")

        # 번호 리스트
        for i, item in enumerate(section.get("numbered", []), 1):
            doc.add_paragraph(f"{i}. {item}")

        # 테이블
        tbl_data = section.get("table")
        if tbl_data:
            _add_table(doc, tbl_data)

        # Phase 박스
        phase_data = section.get("phase_box")
        if phase_data:
            _add_phase_box(doc, phase_data)

    # 콘텐츠 컨트롤(sdt) 제거
    _remove_content_controls(doc)

    # 저장
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out))

    return str(out.resolve())


def _set_cell_shading(cell, color_hex: str):
    """셀 배경색을 설정합니다."""
    tc_pr = cell._element.get_or_add_tcPr()
    shd = parse_xml(
        f'<w:shd {nsdecls("w")} w:fill="{color_hex}" w:val="clear"/>'
    )
    tc_pr.append(shd)


def _set_cell_borders(cell, **kwargs):
    """셀 테두리를 설정합니다.

    kwargs: top, bottom, left, right, insideH, insideV
    각 값은 dict: {"sz": "4", "val": "single", "color": "000000"}
    """
    tc_pr = cell._element.get_or_add_tcPr()
    borders = tc_pr.find(qn("w:tcBorders"))
    if borders is None:
        borders = parse_xml(f'<w:tcBorders {nsdecls("w")}/>')
        tc_pr.append(borders)
    for edge, props in kwargs.items():
        edge_el = parse_xml(
            f'<w:{edge} {nsdecls("w")} w:sz="{props.get("sz", "4")}" '
            f'w:val="{props.get("val", "single")}" '
            f'w:color="{props.get("color", "000000")}" w:space="0"/>'
        )
        existing = borders.find(qn(f"w:{edge}"))
        if existing is not None:
            borders.remove(existing)
        borders.append(edge_el)


def _set_table_borders(table, color_hex: str, sz: str = "8"):
    """테이블 전체 테두리를 설정합니다."""
    tbl_pr = table._tbl.tblPr
    if tbl_pr is None:
        tbl_pr = parse_xml(f'<w:tblPr {nsdecls("w")}/>')
        table._tbl.insert(0, tbl_pr)
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:sz="{sz}" w:val="single" w:color="{color_hex}" w:space="0"/>'
        f'  <w:left w:sz="{sz}" w:val="single" w:color="{color_hex}" w:space="0"/>'
        f'  <w:bottom w:sz="{sz}" w:val="single" w:color="{color_hex}" w:space="0"/>'
        f'  <w:right w:sz="{sz}" w:val="single" w:color="{color_hex}" w:space="0"/>'
        f'  <w:insideH w:sz="4" w:val="single" w:color="{color_hex}" w:space="0"/>'
        f'</w:tblBorders>'
    )
    existing = tbl_pr.find(qn("w:tblBorders"))
    if existing is not None:
        tbl_pr.remove(existing)
    tbl_pr.append(borders)


def _add_table(doc: Document, tbl_data: dict):
    """다크 헤더 + 교차 행 배경 스타일 테이블을 추가합니다."""
    headers = tbl_data["headers"]
    rows = tbl_data["rows"]
    col_widths = tbl_data.get("col_widths", [])
    center_cols = set(tbl_data.get("center_cols", [0]))
    bold_cols = set(tbl_data.get("bold_cols", []))

    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # 헤더 행: 다크 네이비 배경 + 흰색 텍스트
    header_bg = "2B3544"
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        _set_cell_shading(cell, header_bg)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(header)
        run.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.name = "맑은 고딕"
        run.font.size = Pt(10)

    # 데이터 행: 교차 배경색
    for row_idx, row_data in enumerate(rows):
        row = table.add_row()
        for i, val in enumerate(row_data):
            cell = row.cells[i]
            cell.text = ""

            # 교차 행 배경 (짝수=흰색, 홀수=연한 회색)
            if row_idx % 2 == 1:
                _set_cell_shading(cell, "F5F5F5")

            p = cell.paragraphs[0]
            if i in center_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER

            run = p.add_run(val)
            run.font.name = "맑은 고딕"
            run.font.size = Pt(10)

            # 첫 번째 컬럼 또는 지정된 컬럼 굵게 + 파란색
            if i in bold_cols:
                run.bold = True
                run.font.color.rgb = RGBColor(0x19, 0x76, 0xD2)

    # 컬럼 너비
    if col_widths:
        for row in table.rows:
            for i, w in enumerate(col_widths):
                if i < len(row.cells):
                    row.cells[i].width = Cm(w)


def _add_phase_box(doc: Document, phase_data: dict):
    """색상 테두리가 있는 Phase 박스를 추가합니다."""
    title = phase_data["title"]
    items = phase_data["items"]
    color_name = phase_data.get("color", "green")
    colors = _PHASE_COLORS.get(color_name, _PHASE_COLORS["green"])

    # 빈 줄 추가
    doc.add_paragraph()

    # 단일 컬럼 테이블로 박스 생성
    num_rows = 1 + len(items)  # 헤더 + 항목들
    table = doc.add_table(rows=num_rows, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # 테이블 너비를 페이지 폭으로
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    tbl_w = parse_xml(f'<w:tblW {nsdecls("w")} w:w="5000" w:type="pct"/>')
    existing_w = tbl_pr.find(qn("w:tblW"))
    if existing_w is not None:
        tbl_pr.remove(existing_w)
    tbl_pr.append(tbl_w)

    # 테두리 설정
    _set_table_borders(table, colors["border"])

    # 헤더 행
    header_cell = table.rows[0].cells[0]
    header_cell.text = ""
    _set_cell_shading(header_cell, colors["header_bg"])
    p = header_cell.paragraphs[0]
    run = p.add_run(title)
    run.bold = True
    run.font.color.rgb = colors["text"]
    run.font.name = "맑은 고딕"
    run.font.size = Pt(11)

    # 항목 행
    for i, item in enumerate(items):
        cell = table.rows[i + 1].cells[0]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(f"  {item}")
        run.font.name = "맑은 고딕"
        run.font.size = Pt(10)


def _remove_content_controls(doc: Document):
    """문서 XML에서 콘텐츠 컨트롤(sdt) 요소를 제거합니다."""
    body = doc.element.body
    for sdt in body.findall(".//" + qn("w:sdt")):
        parent = sdt.getparent()
        sdt_content = sdt.find(qn("w:sdtContent"))
        if sdt_content is not None:
            idx = list(parent).index(sdt)
            for child in list(sdt_content):
                parent.insert(idx, child)
                idx += 1
        parent.remove(sdt)


# CLI entry point
if __name__ == "__main__":
    sections = [
        {
            "heading": "1. 데이터",
            "table": {
                "headers": ["순위", "항목", "비고"],
                "rows": [
                    ["1", "첫 번째", "메모"],
                    ["2", "두 번째", "메모"],
                ],
                "col_widths": [1.5, 8, 5],
                "center_cols": [0],
                "bold_cols": [1],
            },
        },
        {
            "heading": "2. 실행 계획",
            "phase_box": {
                "title": "Phase 1: 기반 구축 (1~2개월)",
                "color": "green",
                "items": ["항목 1", "항목 2", "항목 3"],
            },
        },
    ]
    path = create_docx(
        title="테스트 문서",
        sections=sections,
        output_path="test_output.docx",
        subtitle="작성일: 2026-03-03",
    )
    print(f"문서 생성 완료: {path}")
