# -*- coding: utf-8 -*-
"""Apply paper-baseline merge content to v4.docx:
- fix PHU LUC B position (currently before main body)
- Ch4: data-source provenance paragraph
- Ch5: new subsection 'So sanh voi baseline tai lap tu tai lieu' (ItemRAG pilot)
- Appendix B.10 (ItemRAG reproduction) + B.11 (amazon source compare)
"""
import zipfile, re, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')

SRC = '52300145_52300150_v4.docx'
WORK = 'v4h_unpacked'
if os.path.isdir(WORK):
    shutil.rmtree(WORK)
os.makedirs(WORK)
with zipfile.ZipFile(SRC) as z:
    z.extractall(WORK)
docpath = os.path.join(WORK, 'word', 'document.xml')
xml = open(docpath, encoding='utf-8').read()

def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def ptext(p):
    return ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', p))

def pstyle(p):
    m = re.search(r'pStyle w:val="([^"]+)"', p)
    return m.group(1) if m else ''

def clean(p):
    p = re.sub(r'\sw14:paraId="[^"]*"', '', p)
    p = re.sub(r'\sw14:textId="[^"]*"', '', p)
    p = re.sub(r'<w:bookmarkStart[^>]*/>', '', p)
    p = re.sub(r'<w:bookmarkEnd[^>]*/>', '', p)
    p = re.sub(r'<w:commentRangeStart[^>]*/>', '', p)
    p = re.sub(r'<w:commentRangeEnd[^>]*/>', '', p)
    p = re.sub(r'<w:commentReference[^>]*/>', '', p)
    return p

def make_para(tmpl, text):
    p = clean(tmpl)
    ts = list(re.finditer(r'<w:t[^>]*>[^<]*</w:t>', p))
    if not ts:
        return p
    parts, last = [], 0
    for k, m in enumerate(ts):
        parts.append(p[last:m.start()])
        if k == 0:
            tag = re.match(r'<w:t[^>]*>', p[m.start():]).group(0)
            if 'xml:space' not in tag:
                tag = tag[:-1] + ' xml:space="preserve">'
            parts.append(tag + esc(text) + '</w:t>')
        last = m.end()
    parts.append(p[last:])
    return ''.join(parts)

def blocks():
    return list(re.finditer(r'<w:p[ >].*?</w:p>|<w:tbl>.*?</w:tbl>', xml, re.S))

_t = {}
_h = {}
for m in blocks():
    b = m.group(0)
    if not b.startswith('<w:p'):
        continue
    t = ptext(b).strip()
    st = pstyle(b)
    if st == 'Nidungvnbn' and 'body' not in _t and len(t) > 80:
        _t['body'] = b
    if st == 'Heading1' and 'PHỤ LỤC A' in t:
        _h['h1'] = b
    if st == 'Heading2' and 'A.1.' in t:
        _h['h2'] = b
    if st == 'Heading3' and 'h3' not in _h:
        _h['h3'] = b
assert 'body' in _t and 'h1' in _h and 'h2' in _h and 'h3' in _h

def find_block(substr):
    for m in blocks():
        b = m.group(0)
        if b.startswith('<w:p') and substr in ptext(b):
            return m
    return None

def insert_after(substr, newblocks):
    global xml
    m = find_block(substr)
    assert m, f'anchor not found: {substr[:60]}'
    xml = xml[:m.end()] + '\n' + '\n'.join(newblocks) + xml[m.end():]

def insert_before_block(match, newblocks):
    """Insert before the Heading-styled block whose text contains match."""
    global xml
    cands = [m for m in blocks()
             if m.group(0).startswith('<w:p') and match in ptext(m.group(0))]
    m = next((c for c in cands if pstyle(c.group(0)).startswith('Heading')), cands[-1] if cands else None)
    assert m, f'anchor not found: {match[:60]}'
    xml = xml[:m.start()] + '\n'.join(newblocks) + '\n' + xml[m.start():]

def replace_para(substr, newtext):
    global xml
    m = find_block(substr)
    assert m, f'anchor not found: {substr[:60]}'
    xml = xml[:m.start()] + make_para(m.group(0), newtext) + xml[m.end():]

def heading(level, text):
    tmpl = {1: _h['h1'], 2: _h['h2'], 3: _h['h3']}[level]
    return make_para(tmpl, text)

B = lambda s: make_para(_t['body'], s)

# ---------- table builder ----------
def tbl_parts(template_xml):
    tblpr = re.search(r'<w:tblPr>.*?</w:tblPr>', template_xml, re.S).group(0)
    tc = re.search(r'<w:tc>.*?</w:tc>', template_xml, re.S).group(0)
    return tblpr, tc

def make_grid(ncols, total_dxa=9000):
    w = total_dxa // ncols
    return f'<w:tblGrid>{"".join(f"<w:gridCol w:w=\"{w}\"/>" for _ in range(ncols))}</w:tblGrid>'

def cell_xml(tc_template, text, bold=False):
    tcpr = re.search(r'<w:tcPr>.*?</w:tcPr>', tc_template, re.S)
    tcpr = tcpr.group(0) if tcpr else ''
    tcpr = re.sub(r'<w:tcW[^>]*/>', '', tcpr)
    tcpr = re.sub(r'<w:gridSpan[^>]*/>', '', tcpr)
    p = re.search(r'<w:p\b.*?</w:p>', tc_template, re.S)
    pinner = p.group(0) if p else ''
    ppr = re.search(r'<w:pPr>.*?</w:pPr>', pinner, re.S)
    ppr = ppr.group(0) if ppr else ''
    rpr = re.search(r'<w:rPr>.*?</w:rPr>', pinner, re.S)
    rpr = rpr.group(0) if rpr else ''
    if bold and rpr:
        if '<w:b/>' not in rpr:
            rpr = rpr.replace('<w:rPr>', '<w:rPr><w:b/>', 1)
    elif bold and not rpr:
        rpr = '<w:rPr><w:b/></w:rPr>'
    para = f'<w:p>{ppr}<w:r>{rpr}<w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p>'
    return f'<w:tc>{tcpr}{para}</w:tc>'

def make_tbl(template_xml, rows, ncols=None):
    tblpr, tc = tbl_parts(template_xml)
    if ncols is None:
        ncols = len(rows[0])
    rows = [list(r) + [''] * (ncols - len(r)) for r in rows]
    trs = ''.join(
        '<w:tr>' + ''.join(cell_xml(tc, c, bold=(ri == 0)) for c in row[:ncols]) + '</w:tr>'
        for ri, row in enumerate(rows))
    return f'<w:tbl>{tblpr}{make_grid(ncols)}{trs}</w:tbl>'

def tbl_caption(text):
    return B(text)

# find a table template (Bảng 5.4 shipped, 4 cols)
tbl_template = None
bl = blocks()
for i, m in enumerate(bl):
    if m.group(0).startswith('<w:p') and 'Bảng 5.4. Kết quả tác tử trên cấu hình triển khai' in ptext(m.group(0)):
        for j in range(i - 1, -1, -1):
            if bl[j].group(0).startswith('<w:tbl'):
                tbl_template = bl[j].group(0)
                break
        break
assert tbl_template, 'table template not found'

# =====================================================================
# STEP 1 — fix PHU LUC B position: move block before 'MO DAU' heading
# to end of document (before final body-level sectPr)
# =====================================================================
bl = blocks()
start_i = end_i = None
for i, m in enumerate(bl):
    b = m.group(0)
    if not b.startswith('<w:p'):
        continue
    t = ptext(b).strip()
    if pstyle(b) == 'Heading1' and t.startswith('PHỤ LỤC B.'):
        start_i = i
    if pstyle(b) == 'Heading1' and t.startswith('MỞ ĐẦU VÀ TỔNG QUAN'):
        end_i = i
        break
assert start_i is not None and end_i is not None and start_i < end_i
cut = xml[bl[start_i].start():bl[end_i].start()]
xml = xml[:bl[start_i].start()] + xml[bl[end_i].start():]
# ensure page break before PHU LUC B heading
if '<w:br w:type="page"/>' not in cut.split('</w:pPr>')[0] and '<w:br w:type="page"/>' not in cut[:3000]:
    # inject a page-break run right after first </w:pPr>
    cut = re.sub(r'(</w:pPr>)', r'\1<w:r><w:br w:type="page"/></w:r>', cut, count=1)
# insert before LAST <w:sectPr (body-level, before </w:body>)
idx = xml.rfind('<w:sectPr')
assert idx > 0
xml = xml[:idx] + cut + '\n' + xml[idx:]
print('step1: moved PHU LUC B to end')

# =====================================================================
# STEP 2 — Ch4 §4.2.1: data-source provenance paragraph
# =====================================================================
insert_after('phần lớn người dùng có rất ít tương tác', [B(
    'Về tính toàn vẹn của dữ liệu gốc, đồ án đã kiểm chứng trên ba miền Amazon Reviews 2023 (Subscription_'
    'Boxes, All_Beauty, Video_Games): ba bản — raw của UCSD, bản trên Hugging Face và bản lưu cục bộ — giống '
    'hệt nhau từng dòng (trùng 100% theo mã băm chuẩn hóa), không có trường hay giá trị nào lệch. Các '
    'trường bị lược bỏ trong corpus (features, description, details, text và siêu dữ liệu lượt đánh giá) '
    'là lựa chọn có chủ đích của pipeline chứ không phải thiếu sót của nguồn; một số trường này vẫn còn '
    'trong dữ liệu gốc và là ứng viên làm giàu cho hướng phát triển (chi tiết ở Phụ lục B.11).')])
print('step2: ch4 provenance')

# =====================================================================
# STEP 3 — Ch5: new Heading3 before 'Đánh giá hiệu năng và chi phí thực thi'
# =====================================================================
newsec = [
    heading(3, 'So sánh với baseline tái lập từ tài liệu'),
    B('Ngoài các baseline nội bộ và đánh giá pool tương đương protocol (Bảng B.12), đồ án tái lập một hệ '
      'thống từ tài liệu — ItemRAG — để so sánh trực tiếp trên cùng dữ liệu. ItemRAG được pin theo commit '
      'và encoder GTE-large-en-v1.5 pin theo revision; toàn bộ catalog Toys_and_Games (622.899 sản phẩm, '
      'khoảng 11,66 triệu tương tác train) được mã hóa và tìm kiếm chính xác trên GPU, bước lấy mẫu lặp '
      '(Step 2) kiểm chứng parity 256/256 danh sách với mã nguồn gốc. Pilot chấm trên cùng 50 yêu cầu '
      'validation, cùng pool10_uniform và cùng manifest với các phương pháp còn lại; RankTool ở đây là bộ '
      'chấm điểm ItemKNN (k = 20) của đồ án fit trên train_core đa miền. Phạm vi fit khác nhau giữa các '
      'phương pháp là một giới hạn của pilot — chi tiết tái lập ở Phụ lục B.10.'),
    make_tbl(tbl_template, [
        ['Phương pháp', 'HR@1', 'HR@5', 'NDCG@5', 'MRR'],
        ['RankTool ItemKNN (đồ án)', '0,700', '0,880', '0,799', '0,790'],
        ['ItemRAG (tái lập)', '0,280', '0,780', '0,538', '0,488'],
        ['Train popularity', '0,680', '0,960', '0,833', '0,795'],
    ], ncols=5),
    tbl_caption('Bảng 5.5. So sánh xếp hạng trên pool10_uniform (50 request validation Toys_and_Games)'),
    B('Kết quả ghép cặp trên 50 request (bootstrap 10.000 lần, seed 42): RankTool ItemKNN vượt ItemRAG 42 '
      'điểm phần trăm về HR@1 (khoảng tin cậy 95%: +24 đến +58); so với train popularity chênh lệch chỉ +2 '
      'điểm phần trăm (khoảng tin cậy −4 đến +10) — tức trong pilot này bộ chấm điểm cộng tác của đồ án '
      'ngang heuristic phổ biến và vượt rõ baseline LLM-agent đã tái lập. Bản thân ItemRAG thua train '
      'popularity trên cùng cohort (0,280 so với 0,680 ở HR@1). Cần đọc đúng phạm vi: đây là so sánh xếp '
      'hạng trên pool 10 ứng viên của 50 request warm-item, chưa phải so sánh end-to-end tác tử; ItemRAG '
      'dùng mô hình ngôn ngữ khác cấu hình của đồ án và phạm vi fit khác nhau; InteRecAgent mới ở mức '
      'audit, chưa có kết quả đo.'),
]
insert_before_block('Đánh giá hiệu năng và chi phí thực thi', newsec)
print('step3: ch5 itemrag section')

# =====================================================================
# STEP 4 — Appendix B.10 + B.11 before final sectPr
# =====================================================================
app = []
app.append(heading(2, 'B.10. Tái lập và so sánh baseline ItemRAG'))
app.append(B('Để có bằng chứng so sánh trực tiếp với một hệ thống từ tài liệu (thay vì chỉ đối chiếu số '
             'đã công bố như ở B.9), đồ án tái lập ItemRAG — hệ gợi ý dựa trên LLM + truy xuất ngữ nghĩa '
             'và đồ thị đồng mua — trên dữ liệu của chính mình. Audit tích hợp (IMPLEMENTATION_AUDIT) đọc '
             'toàn bộ mã hai upstream với 0 lượt gọi LLM: ItemRAG pin tại commit 45f41b1 (repo không có '
             'file license — chỉ gọi qua checkout ngoài repository), encoder Alibaba-NLP/gte-large-en-v1.5 '
             'pin revision 64398e60; InteRecAgent pin tại commit 0959ecb0 (license MIT) mới hoàn tất audit '
             'kiến trúc — chưa có kết quả chạy.'))
app.append(B('Hợp đồng dữ liệu của benchmark: manifest cố định gồm 50 request validation và ba pool '
             '(10/20/100 ứng viên, một mục tiêu mỗi request, âm tính uniform loại trừ lịch sử train), hash '
             'chuẩn hóa a54174c7…; cohort warm-item ưu tiên item đã có trong train và target mới với user '
             '(42 case lịch sử ≤4, 8 case ≥5). Toàn bộ train Toys_and_Games có 11.657.379 tương tác, '
             '6.107.487 user, 622.928 item; warm catalog 622.899 item. Cutoff train 1617737606134, cutoff '
             'validation 1651701127817 — cùng phép chia thời gian toàn cục của đồ án.'))
app.append(B('Tái lập trên Kaggle Tesla T4: fixture parity khớp 256/256 danh sách top-5 có thứ tự với '
             'Step 1 đã pin; Scale 5k/10k mất 63,7/103,4 giây; FullCatalog xử lý 622.899 item trong khoảng '
             '2 giờ 36 phút (RAM đỉnh 5,08 GB, VRAM Torch cấp phát 4,65 GB, torch 2.9.1+cu126). Export '
             'train: 11.657.222/11.657.379 event giữ lại (157 event ngoài titled catalog), 62.034.858 '
             'cặp đồng mua khác 0, build 131,16 giây / đỉnh 1,99 GB; checksum SHA-256 của artifact lưu '
             'trong train report. Truy xuất offline: 646 query item × toàn catalog, 27,22 giây (co-'
             'purchase trực tiếp) và 40,03 giây (semantic + co-purchase); dự toán chi phí LLM cold-cache '
             'khoảng 0,17–0,18 USD, chi phí API thực tế đợt validate = 0.'))
app.append(B('Pilot có LLM: 50 request pool10_uniform, hai bước tóm tắt và xếp hạng dùng gpt-5.6-luna qua '
             'Responses API của nhà cung cấp bên thứ ba; cache 696 phản hồi hoàn tất với 4.197.678 input '
             'token và 376.847 output token; điểm tính lại từ predictions.json khớp metrics.json. Kết quả '
             'ItemRAG: HR@1 = 0,280, HR@5 = 0,780, NDCG@5 = 0,538, NDCG@10 = 0,610, MRR = 0,488 — thua '
             'train popularity (0,680 / 0,960 / 0,833 / 0,795) trên cùng cohort.'))
app.append(B('So sánh ghép cặp (Bảng 5.5, file paired_ranktool_pilot.json): cả ba phương pháp dùng cùng '
             '50 request, cùng pool10_uniform đã khóa; RankTool = BaselineScorer ItemKNN k = 20 của đồ án '
             'fit trên train_core của bundle đa miền, khi chấm lấy lịch sử train Toys trong manifest (146/'
             '500 vị trí ứng viên nằm trong fit core, 44/50 request có tín hiệu CF; item ngoài fit core '
             'nhận điểm 0; hòa điểm xử lý theo thứ tự pool đã khóa). ItemRAG dùng full train Toys, full '
             'warm catalog và LLM riêng — phạm vi fit khác nhau là giới hạn đã ghi nhận. Chênh lệch '
             'ghép cặp HR@1: RankTool vs ItemRAG +0,42 (KTC bootstrap 95% +0,24 đến +0,58; project_only '
             '24, other_only 3); vs train popularity +0,02 (KTC −0,04 đến +0,10; project_only 2, '
             'other_only 1). Bootstrap lấy mẫu lại 50 request ghép cặp 10.000 lần, seed 42.'))
app.append(B('Giới hạn và hướng mở của pilot: cohort 50 request warm-item chỉ là bước kiểm chứng harness '
             'và pipeline — quyết định No-Go cho main benchmark 500–1.000 case cho đến khi cohort temporal '
             'lớn hơn, pool và seed được khóa; đề xuất tiếp theo là 500 request, pool 10 và 20 ghép cặp, '
             'báo theo nhóm popularity của target và độ phủ fit core, thêm biến thể ItemRAG title-only '
             'cùng LLM để tách đóng góp của enrichment. InteRecAgent còn thiếu môi trường Python 3.9, '
             'checkpoint UniRec SASRec và resources settings — trạng thái No-Go pending; số liệu end-to-end '
             'tác tử của các hệ này chưa tồn tại.'))

app.append(heading(2, 'B.11. Kiểm chứng nguồn dữ liệu Amazon Reviews trên ba miền'))
app.append(B('Một kiểm chứng độc lập (compare_amazon_sources.py, chạy 2026-11-24) đối chiếu ba nguồn '
             'dữ liệu Amazon Reviews 2023 trên ba miền Subscription_Boxes, All_Beauty và Video_Games: bản '
             'raw của UCSD, bản trên Hugging Face và bản resource/raw của đồ án. Phương pháp so sánh là '
             'mã băm SHA-1 của JSON chuẩn hóa từng dòng (row-hash), đếm identical_rows và diff giá trị từng '
             'trường.'))
app.append(B('Kết luận: ba nguồn giống hệt nhau 100% trên cả ba miền đã kiểm chứng — Subscription_Boxes '
             '(641 meta / 16.216 review), All_Beauty (112.590 / 701.528), Video_Games (137.269 / '
             '4.624.615) — không trường nào chỉ có ở một nguồn, không giá trị nào lệch. Bản raw của đồ án '
             'cũng trùng tuyệt đối, tức đồ án đang dùng đúng bản raw chứ không phải bản “thiếu field”. '
             'Field bị rớt là do pipeline: stage 1 chỉ giữ 4 cột review (user_id, parent_asin, rating, '
             'timestamp) và corpus chỉ giữ 8 trường meta + categories.'))
app.append(make_tbl(tbl_template, [
    ['Field raw (Video_Games)', 'Non-empty %', 'Trong corpus local'],
    ['features', '71,23', 'bị bỏ'],
    ['description', '62,31', 'bị bỏ'],
    ['details (gồm Date First Available)', '97,51', 'bị bỏ'],
    ['images / videos', '99,90 / 21,06', 'bị bỏ'],
    ['text / title / helpful_vote / verified_purchase (review)', '~100', 'bị bỏ ở stage 1'],
    ['bought_together', '0,0', 'bị bỏ (rỗng mọi miền đã test)'],
], ncols=3))
app.append(tbl_caption('Bảng B.13. Các trường raw đáng chú ý bị pipeline lược bỏ (Video_Games)'))
app.append(B('Đáng chú ý cho đánh giá: details["Date First Available"] có coverage 93,61% ở Video_Games '
             'nhưng chỉ 0,30% ở All_Beauty — coverage phụ thuộc miền, đúng như caveat đã nêu cho cờ '
             'availability_dates; features/description là text tự do chỉ dùng được qua embed/FTS; '
             'verified_purchase và helpful_vote của review có thể phục vụ lọc/rerank trong tương lai. '
             'Caveat kiểm chứng: mới chạy 3/33 miền — Electronics và Toys_and_Games (hai miền lớn nhất '
             'của corpus) chưa được so; categories rỗng 100% ở Subscription_Boxes và All_Beauty là đặc tính '
             'nguồn, không phải lỗi pipeline.'))

idx = xml.rfind('<w:sectPr')
assert idx > 0
xml = xml[:idx] + '\n'.join(app) + '\n' + xml[idx:]
print('step4: appendix B.10/B.11')

open(docpath, 'w', encoding='utf-8').write(xml)

# rezip
if os.path.exists(SRC):
    os.remove(SRC)
with zipfile.ZipFile(SRC, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, dirs, files in os.walk(WORK):
        for f in files:
            fp = os.path.join(root, f)
            z.write(fp, os.path.relpath(fp, WORK).replace(os.sep, '/'))
print('done — repacked')
