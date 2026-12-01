# -*- coding: utf-8 -*-
"""Apply campaign_009 results to v4.docx: shipped-config table, factorial, Phu luc B.8/B.9."""
import zipfile, re, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')

SRC = '52300145_52300150_v4.docx'
WORK = 'v4g_unpacked'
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
    grid = re.search(r'<w:tblGrid>.*?</w:tblGrid>', template_xml, re.S).group(0)
    tc = re.search(r'<w:tc>.*?</w:tc>', template_xml, re.S).group(0)
    return tblpr, grid, tc

def ncols_of(grid):
    return len(re.findall(r'<w:gridCol\b', grid))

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
    tblpr, grid, tc = tbl_parts(template_xml)
    tcols = ncols_of(grid)
    if ncols is None:
        ncols = tcols
    rows = [list(r) + [''] * (ncols - len(r)) for r in rows]
    trs = []
    for ri, row in enumerate(rows):
        cells = ''.join(cell_xml(tc, c, bold=(ri == 0)) for c in row[:ncols])
        trs.append(f'<w:tr>{cells}</w:tr>')
    return f'<w:tbl>{tblpr}{make_grid(ncols)}{"".join(trs)}</w:tbl>'

def tbl_caption(text):
    return B(text)

# find a table template (Bảng 5.2 baseline, 3 cols)
tbl_template = None
bl = blocks()
for i, m in enumerate(bl):
    if m.group(0).startswith('<w:p') and 'Bảng 52.' in ptext(m.group(0)):
        for j in range(i - 1, -1, -1):
            if bl[j].group(0).startswith('<w:tbl'):
                tbl_template = bl[j].group(0)
                break
        break
assert tbl_template, 'table template not found'

# =====================================================================
# MAIN TEXT
# =====================================================================

# 1. 5.2.1 intro: campaign_009 done
replace_para('Bộ đánh giá tác tử trên corpus v3 gồm 238 yêu cầu',
    'Bộ đánh giá tác tử trên corpus v3 gồm 238 yêu cầu thuộc bảy loại (mục 4.4.2), chạy trên validation '
    'với eval_on, hạt giống và K = 10 cố định; mọi cấu hình được so sánh trên cùng bộ yêu cầu này. Chiến '
    'dịch đánh giá nhân tố campaign_009 (thiết kế 8 ô, mục 5.2.3 và Phụ lục B.8) đã hoàn tất; ô cấu hình '
    'triển khai đầy đủ là exp_111 (planner_memory + reflect_rounds + distill_spec). Bảng 5.4 báo cáo kết '
    'quả theo loại yêu cầu của ô này trên toàn bộ 348 request.')

# 2. replace placeholder para with real table + caption
m = find_block('Chờ chiến dịch đánh giá tổng trên cấu hình triển khai')
assert m
shipped_tbl = make_tbl(tbl_template, [
    ['Loại yêu cầu', 'n', 'task_success', 'Ghi chú'],
    ['ambiguous', '6', '1,000', 'luôn hỏi làm rõ đúng'],
    ['unanswerable', '6', '1,000', 'luôn từ chối/làm rõ đúng'],
    ['cold_text', '20', '0,950', '—'],
    ['similar', '40', '0,900', '—'],
    ['exclusion', '40', '0,575', 'thấp do planner_memory — xem B.8'],
    ['descriptive', '196', '0,857', 'loại khó nhất'],
    ['personalized', '40', '0,150', 'task_success chấm nghiêm; answer_ok = 0,650'],
], ncols=4)
xml = xml[:m.start()] + shipped_tbl + '\n' + tbl_caption('Bảng 5.4. Kết quả tác tử trên cấu hình triển khai (campaign_009/exp_111)') + xml[m.end():]

# 3. rewrite "Nhận xét" para
replace_para('Các lượt chạy tham chiếu trên cấu hình trước can thiệp',
    'Nhận xét: trên cấu hình triển khai, ambiguous, unanswerable, cold_text và similar đạt 0,90–1,00; '
    'descriptive — loại khó nhất — đạt 0,857; exclusion chỉ đạt 0,575 và personalized 0,150 do '
    'planner_memory kéo giảm (phân tích nhân tố ở Phụ lục B.8). Kết quả này đo trên stack đầy đủ gồm '
    'distill_spec, spec_category_repair và reflect_rounds — khác với các số tham chiếu trên stack cũ.')

# 4. 5.2.3: add factorial findings para after summary paras
insert_after('nhiệt độ planner 0,7 không tạo khác biệt có ý nghĩa', [B(
    'Thiết kế đánh giá nhân tố 8 ô của campaign_009 (Phụ lục B.8) xác nhận và làm sắc các kết luận trên '
    'toàn bộ không gian cấu hình: distill_spec là điều kiện cần cho loại descriptive — tắt nó task_success '
    'về 0,000 (sàn tool_error) ở cả bốn ô, bật nó đạt 0,56–0,87 tùy ô; reflect_rounds chỉ cộng thêm '
    '0,24–0,31 điểm phần trăm khi distill đang bật — một tương tác thật, không phải hiệu ứng cộng độc lập; '
    'và planner_memory làm exclusion tụt 0,43–0,78 ở cả bốn ô so với planner thuần — memory thiên về sản '
    'phẩm nhất quán lịch sử, đụng trực tiếp ràng buộc loại trừ.')])

# 5. 5.5.1 achieved: update shipped numbers
replace_para('chiến dịch tổng trên cấu hình triển khai đang chờ',
    'chiến dịch đánh giá nhân tố campaign_009 hoàn tất: ô cấu hình triển khai (exp_111) đạt task_success '
    '0,857 trên loại khó nhất (descriptive) và 0,90–1,00 trên ambiguous/unanswerable/cold_text/similar; '
    'đánh giá pool tương đương tài liệu và judge mức claim đã triển khai.')

# 6. 5.5.2 unresolved: add memory-exclusion caveat
insert_after('scorer học và lọc danh mục áp đại trà chưa vượt baseline', [B(
    'Trên cấu hình triển khai, exclusion đạt 0,575 và personalized 0,150 — thấp hơn đáng kể so với các ô '
    'planner thuần trong cùng chiến dịch; phân tích nhân tố (Phụ lục B.8) cho thấy planner_memory là '
    'nguyên nhân chính ở exclusion, một tương tác chỉ lộ ra khi bật đồng thời cả ba thành phần.')])

# 7. Ket luan para: fix agent-tier numbers to shipped results
replace_para('nâng task_success trên loại khó nhất (descriptive) từ 0,480 lên 0,837; các loại yêu cầu chuẩn đạt 0,85–1,00 trên bộ đánh giá',
    'nâng task_success trên loại khó nhất (descriptive) từ 0,480 lên 0,837 trong các thí nghiệm từng arm, '
    'và đạt 0,857 trên chiến dịch nhân tố đầy đủ; các loại ambiguous/unanswerable/cold_text/similar đạt '
    '0,90–1,00, trong khi exclusion (0,575) và personalized (0,150) chịu ảnh hưởng của planner_memory — '
    'tương tác được phân tích ở Phụ lục B.8.')

# 8. Ket luan: mention campaign in closing
replace_para('và chiến dịch đánh giá tổng trên cấu hình triển khai để củng cố kết luận thống kê',
    'và mở rộng chiến dịch nhân tố sang các loại yêu cầu còn lại để củng cố kết luận thống kê.')

# =====================================================================
# PHU LUC B.8 + B.9 — appended before final sectPr
# =====================================================================
last_sect = None
for m in blocks():
    if m.group(0).startswith('<w:p') and '<w:sectPr' in m.group(0):
        last_sect = m
assert last_sect

app = []
app.append(heading(2, 'B.8. Chiến dịch đánh giá nhân tố campaign_009'))
app.append(B('Chiến dịch campaign_009 là đánh giá nhân tố đầy đủ trên validation: thiết kế lập phương 8 ô '
             'theo ba bit cấu hình — agents (planner = 0 / planner_memory = 1), reflect_rounds (0/1) và '
             'distill_spec (0/1) — mỗi ô chạy toàn bộ 348 request với cùng seed và K = 10; các cờ nền còn '
             'lại (availability_dates, exclude_categories, prompt v3, spec_category_repair, inference '
             'template) giữ nguyên của cấu hình triển khai. Tên ô theo quy ước exp_<agents><reflect>'
             '<distill>; ví dụ exp_011 = planner + reflect ON + distill ON, exp_111 = planner_memory + '
             'reflect ON + distill ON = cấu hình triển khai đầy đủ (ô duy nhất bật pool_eval). Mỗi tương '
             'phản được chấm bằng so sánh ghép cặp trên 348 request với bootstrap 10.000 lần, kiểm định '
             'McNemar cho chỉ số nhị phân; tổng cộng 12 tương phản.'))
app.append(make_tbl(tbl_template, [
    ['Ô', 'Agents', 'Reflect', 'Distill', 'Descriptive task_success', 'Exclusion task_success'],
    ['exp_000', 'planner', '0', '0', '0,000', '1,000'],
    ['exp_001', 'planner', '0', '1', '0,561', '1,000'],
    ['exp_010', 'planner', '1', '0', '0,000', '1,000'],
    ['exp_011', 'planner', '1', '1', '0,867', '1,000'],
    ['exp_100', 'planner_memory', '0', '0', '0,000', '0,225'],
    ['exp_101', 'planner_memory', '0', '1', '0,617', '0,425'],
    ['exp_110', 'planner_memory', '1', '0', '0,000', '0,425'],
    ['exp_111 (triển khai)', 'planner_memory', '1', '1', '0,857', '0,575'],
], ncols=6))
app.append(tbl_caption('Bảng B.11. Thiết kế nhân tố 8 ô và task_success theo loại'))
app.append(B('Ba phát hiện chính của chiến dịch: (i) distill_spec là điều kiện cần cho loại descriptive — '
             'tắt nó task_success về 0,000 ở cả bốn ô (sàn tool_error do đặc tả không có danh mục hợp lệ), '
             'bật nó đạt 0,561–0,867 tùy ô; hiệu ứng +0,56 đến +0,87 điểm phần trăm ở mọi ô reflect × '
             'memory, p < 0,001 với McNemar gần như không có bất đồng — đồng thời cứu unanswerable ở 3/4 '
             'ô. (ii) reflect_rounds chỉ cộng thêm +0,24 đến +0,31 điểm phần trăm khi distill đang bật '
             '(exp_001 → exp_011: 0,561 → 0,867; exp_101 → exp_111: 0,617 → 0,857), còn ở sàn distill-off '
             'không có hiệu ứng — một tương tác thật chỉ lộ ra trong thiết kế nhân tố đầy đủ. (iii) '
             'planner_memory không cho lợi ích nào nhưng làm exclusion tụt 0,43–0,78 ở cả bốn ô so với '
             'planner thuần (p < 0,001): memory thiên về sản phẩm nhất quán với lịch sử, đụng trực tiếp '
             'ràng buộc loại trừ. Ô tốt nhất cho descriptive là exp_011 (planner + reflect + distill: '
             '0,867); ô triển khai exp_111 đạt 0,857 — chênh lệch nằm trong nhiễu — đổi lại exclusion thấp '
             'hơn (0,575 so với 1,000).'))
app.append(B('Caveat hạ tầng của chiến dịch: sáu ô không-phải-baseline ban đầu bị giết bởi giới hạn '
             'experiment_timeout_seconds = 7200 — mọi ca chết đúng ~2 giờ, không phải OOM (máy 15GB đủ '
             'khi chạy đơn lẻ); các ô được phục hồi bằng chạy lại --resume trên config overlay đã lưu và '
             'điểm số được tính lại bằng script tái hiện logic ablation của campaign runner; timeout đã '
             'được nâng lên 21.600 giây sau chiến dịch. Đây là sự cố vận hành, không phải kết quả.'))

app.append(heading(2, 'B.9. Đánh giá pool tương đương tài liệu (campaign_009/exp_111)'))
app.append(B('Để so sánh với các hệ thống agentic trong tài liệu — vốn gần như luôn báo cáo top-k trên '
             'pool ứng viên — exp_111 chạy thêm pool_eval: pool gồm 1 mục tiêu + N−1 âm tính lấy ngẫu '
             'nhiên, xáo trộn vị trí, âm tính loại trừ lịch sử nhân quả của người dùng; hai chính sách âm '
             'tính domain_matched (cùng miền với mục tiêu — tương đương setup một miền của MemRec/ItemRAG) '
             'và global_random (toàn catalog 3 miền — kiểm tra độ bền); hai ranker scorer (CF/ItemKNN) và '
             'agent (LLM xếp hạng tiêu đề ứng viên theo yêu cầu + lịch sử). Quy mô: 311 request có mục '
             'tiêu, 1.862 lượt gọi LLM cho agent ranker, agent_ok/agent_parse_ok = 100%, 0 lỗi provider.'))
app.append(make_tbl(tbl_template, [
    ['Chính sách âm', 'Pool', 'Ranker', 'HR@1', 'HR@3', 'HR@5', 'NDCG@5', 'MRR'],
    ['domain_matched', '10', 'scorer', '0,489', '0,728', '0,799', '0,647', '0,639'],
    ['domain_matched', '10', 'agent', '0,362', '0,628', '0,767', '0,561', '0,538'],
    ['domain_matched', '20', 'scorer', '0,428', '0,640', '0,698', '0,555', '0,564'],
    ['domain_matched', '20', 'agent', '0,260', '0,476', '0,595', '0,413', '0,414'],
    ['domain_matched', '50', 'scorer', '0,286', '0,508', '0,572', '0,424', '0,427'],
    ['domain_matched', '50', 'agent', '0,206', '0,305', '0,373', '0,274', '0,303'],
    ['global_random', '10', 'scorer', '0,528', '0,718', '0,812', '0,664', '0,658'],
    ['global_random', '10', 'agent', '0,495', '0,754', '0,864', '0,681', '0,654'],
    ['global_random', '20', 'scorer', '0,412', '0,627', '0,698', '0,552', '0,552'],
    ['global_random', '20', 'agent', '0,367', '0,605', '0,714', '0,530', '0,520'],
    ['global_random', '50', 'scorer', '0,286', '0,505', '0,598', '0,433', '0,429'],
    ['global_random', '50', 'agent', '0,238', '0,402', '0,527', '0,369', '0,369'],
], ncols=8))
app.append(tbl_caption('Bảng B.12. Kết quả pool_eval tổng hợp (exp_111)'))
app.append(B('Lưu ý bắt buộc khi đọc bảng so sánh với tài liệu: các con số xếp hạng trên pool (HR@K, '
             'NDCG, MRR so với MemRec/ItemRAG và các hệ khác) KHÔNG so sánh trực tiếp được, vì (a) cách '
             'chọn mục tiêu khác — đồ án đánh giá tác vụ đa mục tiêu có điều kiện yêu cầu dưới protocol '
             'thời gian nhân quả, còn các bài kia là bài toán history → next-item một mục tiêu; (b) đầu '
             'vào/đầu ra khác — yêu cầu ngôn ngữ tự nhiên đi vào, danh sách gợi ý + câu trả lời đi ra, so '
             'với dự đoán next-item ngầm. Bảng B.12 vì vậy được đóng khung là số tham chiếu/tương đương '
             'protocol, không phải bằng chứng “hệ thống tốt hơn X”. Hàng tương đương protocol nhất là '
             'domain_matched | pool10 | scorer: HR@5 = 0,799, MRR = 0,639 — nằm trong khoảng các bài pool-'
             'protocol đã công bố. Kiểm toán protocol trên mã nguồn các repo (memrec, RecAI, ItemRAG, '
             'AgentCFpp) xác nhận pool construction giống hệt (1 dương + N−1 âm loại trừ lịch sử, xáo '
             'trộn vị trí); khác biệt còn lại là điều kiện đầu vào (lịch sử + văn bản yêu cầu — tập cha của '
             'chỉ lịch sử) và khả năng >1 mục tiêu dương mỗi pool. Về chia thời gian: các repo kia đều '
             'leave-out theo từng người dùng, còn đồ án dùng chia giai đoạn toàn cục train/validation/'
             'test theo timestamp với che phủ danh mục nhân quả — chặt hơn về nhân quả và cho độ phủ đánh '
             'giá dày hơn (348 request so với ~1 mục tiêu test mỗi người dùng).'))
app.append(B('Phân tích theo loại ở pool10/domain_matched (agent thắng/thua/hòa trên HR@5; ΔMRR trung '
             'bình): descriptive 26/17/153, ΔMRR −0,016; personalized 1/10/29, −0,253; exclusion 0/6/9, '
             '−0,413; similar 2/5/31, −0,229; cold_text 2/3/15, −0,161. Trên pool10/global_random, '
             'descriptive lật thành 32/10, ΔMRR +0,106. Giải thích cấu trúc: agent ranker chỉ thấy tiêu đề '
             'item + văn bản yêu cầu + tiêu đề lịch sử — một LLM “lạnh” không có dữ liệu tương tác; scorer '
             'xếp hạng bằng tín hiệu cộng tác CF/ItemKNN thật. Trên pool cùng miền, âm tính là item cùng '
             'miền có tiêu đề tương tự — phân biệt chúng đòi hỏi gu riêng của người dùng chỉ tồn tại trong '
             'ma trận tương tác. Mẫu theo loại xác nhận: descriptive có văn bản yêu cầu mang tín hiệu phân '
             'biệt (“cozy game for rainy weekends”) nên LLM khớp tiêu đề cạnh tranh được và thắng áp đảo '
             'trên pool toàn cục; còn personalized/similar/exclusion có tín hiệu nằm trong lịch sử và ràng '
             'buộc — chỉ đến agent dưới dạng danh sách tiêu đề phẳng nên scorer thắng, tệ nhất ở exclusion '
             '(LLM xử lý phủ định kém trên danh sách tiêu đề, ΔMRR −0,41); pool50/domain_matched lật cả '
             'descriptive (35/47) vì distractor cùng miền dày hơn lấn át ngữ nghĩa mức tiêu đề. Kết luận '
             'cho luận văn: hai ranker bổ sung cho nhau — LLM ranker chỉ cạnh tranh khi văn bản yêu cầu mang '
             'tín hiệu phân biệt; khi tín hiệu sở thích nằm trong lịch sử người dùng thì scorer CF áp đảo.'))
app.append(B('Đối chiếu với số đã công bố (tham chiếu, không phải bảng xếp hạng): RecMind (Amazon Beauty, '
             'pool 100) báo HR@10 = 0,156, NDCG@10 = 0,106 — thua P5 = 0,216; nhóm ItemRAG/MemRec/AgentCF++ '
             '(pool 10, lịch sử trung bình ~28 mục) ở tầm HR/NDCG@k trung bình, hỗn hợp so với SASRec; '
             'InteRecAgent đo retrieval R@5 toàn catalog trên snapshot tĩnh không protocol thời gian. Ma '
             'trận miền đầy đủ từng bài ở B.2.4.'))

xml = xml[:last_sect.start()] + '\n'.join(app) + '\n' + xml[last_sect.start():]

open(docpath, 'w', encoding='utf-8').write(xml)
print('done — campaign_009 applied')
