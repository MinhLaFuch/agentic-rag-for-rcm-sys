# -*- coding: utf-8 -*-
"""Convert update_report_1128.md -> update_report_1128.docx (Times New Roman, thesis-like)."""
import re, sys
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SRC = r"C:\Users\ph181\Documents\Repositories\agentic-rag-for-rcm-sys\thesis_work\update_report_1128.md"
DST = r"C:\Users\ph181\Documents\Repositories\agentic-rag-for-rcm-sys\thesis_work\update_report_1128.docx"

doc = Document()

# Page setup A4 + margins similar to thesis
for s in doc.sections:
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.top_margin = s.bottom_margin = Cm(2.0)
    s.left_margin = s.right_margin = Cm(2.5)

# Base style
st = doc.styles['Normal']
st.font.name = 'Times New Roman'
st.font.size = Pt(13)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
pf = st.paragraph_format
pf.space_after = Pt(6)
pf.line_spacing = 1.15

for name, size in [('Heading 1', 16), ('Heading 2', 14), ('Heading 3', 13)]:
    h = doc.styles[name]
    h.font.name = 'Times New Roman'
    h.font.size = Pt(size)
    h.font.bold = True
    h.font.color.rgb = RGBColor(0, 0, 0)
    h.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')

def add_runs(p, text):
    """Render **bold** and `code` inline."""
    for tok in re.split(r'(\*\*[^*]+\*\*|`[^`]+`)', text):
        if not tok:
            continue
        if tok.startswith('**') and tok.endswith('**'):
            r = p.add_run(tok[2:-2]); r.bold = True
        elif tok.startswith('`') and tok.endswith('`'):
            r = p.add_run(tok[1:-1]); r.font.name = 'Consolas'; r.font.size = Pt(11)
        else:
            p.add_run(tok)

def set_cell_bg(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:fill'), color)
    tcPr.append(shd)

lines = open(SRC, encoding='utf-8').read().splitlines()
i = 0
in_table = False
table_rows = []

def flush_table():
    global table_rows, in_table
    if not table_rows:
        return
    ncol = max(len(r) for r in table_rows)
    t = doc.add_table(rows=0, cols=ncol)
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for ri, row in enumerate(table_rows):
        cells = t.add_row().cells
        for ci in range(ncol):
            txt = row[ci] if ci < len(row) else ''
            cells[ci].text = ''
            p = cells[ci].paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            add_runs(p, txt)
            for r in p.runs:
                r.font.size = Pt(11)
                if ri == 0:
                    r.bold = True
            if ri == 0:
                set_cell_bg(cells[ci], 'D9D9D9')
    doc.add_paragraph()
    table_rows = []

while i < len(lines):
    line = lines[i].rstrip()
    if line.startswith('|'):
        # table row; skip separator rows
        cells = [c.strip() for c in line.strip('|').split('|')]
        if not all(re.fullmatch(r':?-{2,}:?', c) for c in cells):
            table_rows.append(cells)
        i += 1
        continue
    else:
        flush_table()

    if not line.strip():
        i += 1; continue
    if line.startswith('# '):
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(line[2:]); r.bold = True; r.font.size = Pt(18)
        p.paragraph_format.space_after = Pt(12)
    elif line.startswith('## '):
        doc.add_heading(line[3:], level=1)
    elif line.startswith('### '):
        doc.add_heading(line[4:], level=2)
    elif line.startswith('#### '):
        doc.add_heading(line[5:], level=3)
    elif line.startswith('---'):
        pass
    elif re.match(r'^\d+\.\s', line):
        p = doc.add_paragraph(style='List Number')
        add_runs(p, re.sub(r'^\d+\.\s', '', line))
    elif line.startswith('- '):
        p = doc.add_paragraph(style='List Bullet')
        add_runs(p, line[2:])
    elif line.startswith('  - '):
        p = doc.add_paragraph(style='List Bullet 2')
        add_runs(p, line[4:])
    else:
        p = doc.add_paragraph()
        add_runs(p, line)
    i += 1

flush_table()
doc.save(DST)
print('saved', DST)
