"""Converts Markdown documents in docs/ to professionally styled Microsoft Word (.docx) files.

Handles:
- Headings (#, ##, ###, ####)
- Markdown tables with styled headers, alternating shading, and borders
- Code blocks (```) with monospace font and container shading
- Callouts / blockquotes (>)
- Bullet lists and numbered lists
- Inline formatting (**bold**, *italic*, `code`)
- Clean paragraph margins and professional typography
"""

import os
import re
from pathlib import Path
from typing import List, Tuple
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn


def set_cell_background(cell, hex_color: str):
    """Sets background color of a table cell."""
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tc_pr.append(shd)


def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    """Sets internal padding for a table cell."""
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tc_pr.append(tc_mar)


def add_inline_formatted_text(paragraph, text: str):
    """Parses inline bold, italic, and code markdown tokens and adds runs."""
    # Pattern to match **bold**, *italic*, and `code`
    pattern = re.compile(r'(\*\*.*?\*\*|\*.*?\*|`.*?`)')
    tokens = pattern.split(text)

    for token in tokens:
        if not token:
            continue
        if token.startswith('**') and token.endswith('**') and len(token) >= 4:
            run = paragraph.add_run(token[2:-2])
            run.bold = True
        elif token.startswith('*') and token.endswith('*') and len(token) >= 2:
            run = paragraph.add_run(token[1:-1])
            run.italic = True
        elif token.startswith('`') and token.endswith('`') and len(token) >= 2:
            run = paragraph.add_run(token[1:-1])
            run.font.name = 'Consolas'
            run.font.size = Pt(9.5)
            run.font.color.rgb = RGBColor(15, 23, 42)  # Slate-900
        else:
            paragraph.add_run(token)


def style_document(doc: docx.Document):
    """Applies global typography and margin defaults."""
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # Base Normal style
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    font.color.rgb = RGBColor(51, 65, 85)  # Slate-700


def convert_markdown_to_docx(md_path: Path, output_docx_path: Path):
    """Converts a single markdown file to a styled .docx file."""
    print(f"Converting: {md_path.name} -> {output_docx_path.name}")
    
    with open(md_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    doc = docx.Document()
    style_document(doc)

    i = 0
    total_lines = len(lines)
    in_code_block = False
    code_block_lines: List[str] = []
    table_lines: List[str] = []

    while i < total_lines:
        line = lines[i].rstrip('\r\n')

        # Check for code block boundary
        if line.strip().startswith('```'):
            if in_code_block:
                # End of code block: flush to single-cell styled table
                code_text = '\n'.join(code_block_lines)
                table = doc.add_table(rows=1, cols=1)
                table.alignment = WD_TABLE_ALIGNMENT.CENTER
                cell = table.cell(0, 0)
                set_cell_background(cell, "F8FAFC")  # Slate-50
                set_cell_margins(cell, top=140, bottom=140, left=200, right=200)

                # Set cell borders
                tc_pr = cell._tc.get_or_add_tcPr()
                tc_borders = parse_xml(
                    f'<w:tcBorders {nsdecls("w")}>'
                    f'<w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
                    f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
                    f'<w:left w:val="single" w:sz="18" w:space="0" w:color="0284C7"/>'
                    f'<w:right w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
                    f'</w:tcBorders>'
                )
                tc_pr.append(tc_borders)

                cp = cell.paragraphs[0]
                cp.paragraph_format.space_before = Pt(2)
                cp.paragraph_format.space_after = Pt(2)
                cp.paragraph_format.line_spacing = 1.15
                c_run = cp.add_run(code_text)
                c_run.font.name = 'Consolas'
                c_run.font.size = Pt(9.0)
                c_run.font.color.rgb = RGBColor(15, 23, 42)

                doc.add_paragraph().paragraph_format.space_after = Pt(4)

                in_code_block = False
                code_block_lines = []
            else:
                # Start code block
                in_code_block = True
                code_block_lines = []
            i += 1
            continue

        if in_code_block:
            code_block_lines.append(line)
            i += 1
            continue

        # Check for table rows
        if line.strip().startswith('|') and line.strip().endswith('|'):
            table_lines.append(line.strip())
            i += 1
            # Look ahead to see if table continues
            if i < total_lines and not (lines[i].strip().startswith('|') and lines[i].strip().endswith('|')):
                # Flush table
                process_markdown_table(doc, table_lines)
                table_lines = []
            elif i == total_lines:
                process_markdown_table(doc, table_lines)
                table_lines = []
            continue

        # Blank lines
        if not line.strip():
            i += 1
            continue

        # Horizontal rule
        if line.strip() in ['---', '***', '___']:
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            p_border = parse_xml(
                f'<w:pBdr {nsdecls("w")}>'
                f'<w:bottom w:val="single" w:sz="6" w:space="1" w:color="E2E8F0"/>'
                f'</w:pBdr>'
            )
            p._p.get_or_add_pPr().append(p_border)
            i += 1
            continue

        # Headings
        if line.startswith('# '):
            p = doc.add_heading(level=1)
            p.paragraph_format.space_before = Pt(16)
            p.paragraph_format.space_after = Pt(6)
            add_inline_formatted_text(p, line[2:].strip())
            for r in p.runs:
                r.font.name = 'Calibri'
                r.font.size = Pt(20)
                r.font.bold = True
                r.font.color.rgb = RGBColor(15, 23, 42)  # Slate-900
            i += 1
            continue

        if line.startswith('## '):
            p = doc.add_heading(level=2)
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(4)
            add_inline_formatted_text(p, line[3:].strip())
            for r in p.runs:
                r.font.name = 'Calibri'
                r.font.size = Pt(15)
                r.font.bold = True
                r.font.color.rgb = RGBColor(30, 41, 59)  # Slate-800
            i += 1
            continue

        if line.startswith('### '):
            p = doc.add_heading(level=3)
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(3)
            add_inline_formatted_text(p, line[4:].strip())
            for r in p.runs:
                r.font.name = 'Calibri'
                r.font.size = Pt(12.5)
                r.font.bold = True
                r.font.color.rgb = RGBColor(51, 65, 85)  # Slate-700
            i += 1
            continue

        if line.startswith('#### '):
            p = doc.add_heading(level=4)
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            add_inline_formatted_text(p, line[5:].strip())
            for r in p.runs:
                r.font.name = 'Calibri'
                r.font.size = Pt(11)
                r.font.bold = True
                r.font.color.rgb = RGBColor(71, 85, 105)
            i += 1
            continue

        # Blockquote / Callout (> [!NOTE], etc.)
        if line.startswith('>'):
            content = line.lstrip('> ').strip()
            # Handle callout markers
            if content.startswith('[!'):
                callout_title = content.replace('[!', '').replace(']', '')
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(6)
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.left_indent = Inches(0.25)
                run = p.add_run(f"[{callout_title}] ")
                run.bold = True
                run.font.color.rgb = RGBColor(2, 132, 199)  # Cyan-600
            else:
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.left_indent = Inches(0.25)
                add_inline_formatted_text(p, content)
                for r in p.runs:
                    r.font.italic = True
                    r.font.color.rgb = RGBColor(71, 85, 105)
            i += 1
            continue

        # Bullet list (- or *)
        if re.match(r'^\s*[-*]\s+', line):
            text = re.sub(r'^\s*[-*]\s+', '', line)
            p = doc.add_paragraph(style='List Bullet')
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.15
            add_inline_formatted_text(p, text)
            i += 1
            continue

        # Numbered list (1. , 2. )
        if re.match(r'^\s*\d+\.\s+', line):
            text = re.sub(r'^\s*\d+\.\s+', '', line)
            p = doc.add_paragraph(style='List Number')
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.15
            add_inline_formatted_text(p, text)
            i += 1
            continue

        # Standard Paragraph
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.15
        add_inline_formatted_text(p, line)
        i += 1

    # Save document
    output_docx_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_docx_path))
    print(f"Successfully generated: {output_docx_path}")


def process_markdown_table(doc: docx.Document, table_lines: List[str]):
    """Parses markdown table lines and generates a styled Word table."""
    if len(table_lines) < 2:
        return

    # Parse rows and cells
    parsed_rows = []
    for line in table_lines:
        cells = [c.strip() for c in line.split('|')[1:-1]]
        parsed_rows.append(cells)

    header = parsed_rows[0]
    # Check if row 1 is a delimiter (e.g., :--- or ---)
    is_delim = all(re.match(r'^:?-+:?$', c) for c in parsed_rows[1])
    data_rows = parsed_rows[2:] if is_delim else parsed_rows[1:]

    col_count = len(header)
    row_count = 1 + len(data_rows)

    table = doc.add_table(rows=row_count, cols=col_count)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Style Header Row
    for col_idx, text in enumerate(header):
        cell = table.cell(0, col_idx)
        set_cell_background(cell, "0F172A")  # Slate-900
        set_cell_margins(cell, top=120, bottom=120, left=140, right=140)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(text)
        run.bold = True
        run.font.name = 'Calibri'
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(255, 255, 255)

    # Style Data Rows
    for row_idx, row_cells in enumerate(data_rows):
        bg_color = "F8FAFC" if (row_idx % 2 == 1) else "FFFFFF"
        for col_idx in range(col_count):
            cell = table.cell(row_idx + 1, col_idx)
            set_cell_background(cell, bg_color)
            set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            cell_text = row_cells[col_idx] if col_idx < len(row_cells) else ""
            add_inline_formatted_text(p, cell_text)
            for r in p.runs:
                r.font.name = 'Calibri'
                r.font.size = Pt(9.5)

    # Add space after table
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)


def main():
    repo_root = Path(r"C:\Users\SOMESH BHARATHWAJ\Documents\EvoACADEMY\EvoAcademy")
    
    # 1. Main Architecture Master Dossier
    arch_md = repo_root / "docs" / "architecture" / "EVOACADEMY_ARCHITECTURE_MASTER_DOCUMENT.md"
    arch_docx = repo_root / "docs" / "architecture" / "EVOACADEMY_ARCHITECTURE_MASTER_DOCUMENT.docx"
    if arch_md.exists():
        convert_markdown_to_docx(arch_md, arch_docx)

    # 2. All Reports in docs/reports/
    reports_dir = repo_root / "docs" / "reports"
    for md_file in reports_dir.glob("*.md"):
        docx_file = reports_dir / f"{md_file.stem}.docx"
        convert_markdown_to_docx(md_file, docx_file)

    # 3. Export all to a unified word_documents directory for convenience
    export_dir = repo_root / "docs" / "word_documents"
    export_dir.mkdir(parents=True, exist_ok=True)
    
    # Copy all generated .docx into word_documents
    import shutil
    if arch_docx.exists():
        shutil.copy2(arch_docx, export_dir / arch_docx.name)
    for docx_file in reports_dir.glob("*.docx"):
        shutil.copy2(docx_file, export_dir / docx_file.name)

    print(f"\nAll generated Word documents are accessible in:\n- docs/architecture/\n- docs/reports/\n- docs/word_documents/")


if __name__ == "__main__":
    main()
