# -*- coding: utf-8 -*-
"""Apply THESIS_UPDATE_CONTEXT plan to v4.docx: Ch4/Ch5/Ket luan + Phu luc B."""
import zipfile, re, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')

SRC = '52300145_52300150_v4.docx'
WORK = 'v4f_unpacked'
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

def find_block(substr, start=0):
    for m in blocks():
        b = m.group(0)
        if b.startswith('<w:p') and substr in ptext(b):
            return m
    return None

def find_tbl_before(caption_substr):
    bl = blocks()
    for i, m in enumerate(bl):
        if m.group(0).startswith('<w:p') and caption_substr in ptext(m.group(0)):
            for j in range(i - 1, -1, -1):
                if bl[j].group(0).startswith('<w:tbl'):
                    return bl[j]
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

def replace_block(substr, newblock):
    global xml
    m = find_block(substr)
    assert m, f'anchor not found: {substr[:60]}'
    xml = xml[:m.start()] + newblock + xml[m.end():]

def delete_para(substr):
    global xml
    m = find_block(substr)
    assert m, f'anchor not found: {substr[:60]}'
    xml = xml[:m.start()] + xml[m.end():]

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

def make_grid(ncols, total_dxa=None):
    if total_dxa is None:
        total_dxa = 9000
    w = total_dxa // ncols
    cols = ''.join(f'<w:gridCol w:w="{w}"/>' for _ in range(ncols))
    return f'<w:tblGrid>{cols}</w:tblGrid>'

def cell_xml(tc_template, text, bold=False):
    """Build one <w:tc> keeping tcPr/pPr/rPr of template cell."""
    tcpr = re.search(r'<w:tcPr>.*?</w:tcPr>', tc_template, re.S)
    tcpr = tcpr.group(0) if tcpr else ''
    tcpr = re.sub(r'<w:tcW[^>]*/>', '', tcpr)
    tcpr = re.sub(r'<w:gridSpan[^>]*/>', '', tcpr)
    # find first paragraph's pPr and first run's rPr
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
    """rows: list[list[str]]; first row treated as header (bold)."""
    tblpr, grid, tc = tbl_parts(template_xml)
    tcols = ncols_of(grid)
    if ncols is None:
        ncols = tcols
    # normalize rows to ncols
    rows = [list(r) + [''] * (ncols - len(r)) for r in rows]
    trs = []
    for ri, row in enumerate(rows):
        cells = ''.join(cell_xml(tc, c, bold=(ri == 0)) for c in row[:ncols])
        trs.append(f'<w:tr>{cells}</w:tr>')
    gridxml = make_grid(ncols)
    return f'<w:tbl>{tblpr}{gridxml}{"".join(trs)}</w:tbl>'

def tbl_caption(text):
    return B(text)

# =====================================================================
# CH4 EDITS
# =====================================================================

# E1: research question at end of 4.1.1
insert_after('khả năng lập kế hoạch hợp lệ, chọn đúng công cụ, đáp ứng ràng buộc, hỏi lại khi yêu cầu mơ hồ, cũng như chất lượng danh sách, độ trễ và chi phí', [B(
    'Câu hỏi nghiên cứu trung tâm của chương đánh giá là: hệ thống gợi ý tác tử đánh mất sản phẩm mục tiêu ở '
    'khâu nào — hiểu yêu cầu, truy xuất, điều kiện đủ tư cách trong danh mục, xếp hạng, hay độ khó nội tại của '
    'tác vụ? Để trả lời, mỗi tầng được đo riêng (mục 4.3 đến 4.5) thay vì chỉ nhìn vào danh sách cuối cùng.')])

# E2: request suite numbers (238 req, 7 kinds)
replace_para('Gói dữ liệu hiện tại (multi_domain',
    'Gói dữ liệu hiện tại (multi_domain, lõi temporal_train_core) gồm khoảng 64,07 triệu tương tác gộp, chia '
    'thành khoảng 48,77 triệu train / 7,79 triệu validation / 7,51 triệu test theo các mốc thời gian tường '
    'minh; kho sản phẩm ItemCorpus có 2.637.776 sản phẩm; ánh xạ người dùng khoảng 23,3 triệu; mô hình ItemKNN '
    'huấn luyện trên train_core. Tập yêu cầu đánh giá trên validation gồm 238 yêu cầu với hạt giống cố định, '
    'K = 10, chia theo bảy loại: personalized (40), similar (40), cold_text (20), exclusion (40), descriptive '
    '(86 — truy vấn do LLM viết từ mô tả oracle của sản phẩm giữ lại, nạp qua file riêng '
    'descriptive_queries), ambiguous (6) và unanswerable (6); mỗi yêu cầu thuộc một trong ba phân đoạn người '
    'dùng warm/sparse/cold theo độ dài lịch sử.')

# E3: causal visibility para after Kho thông tin sản phẩm
insert_after('nên ràng buộc giá không thể xác nhận khớp', [B(
    'Về độ khả dụng theo thời gian, một sản phẩm chỉ được coi là hiển thị tại mốc đánh giá khi mốc nhìn thấy đầu '
    'tiên của nó (first_seen_ts) không muộn hơn mốc đó, hoặc ngày “Date First Available” đã phân tích tích lũy '
    '(khoảng 1,85 triệu sản phẩm có mốc này) sớm hơn mốc đó. Do first_seen_ts chỉ là proxy nên sai lệch theo hướng '
    'bảo thủ — che bớt sản phẩm thực tế đã tồn tại chứ không làm rò rỉ tương lai.')])

# E4: request kinds count in 4.4.2
replace_para('Do không có nhật ký truy vấn thật, bộ yêu cầu được sinh tự động',
    'Do không có nhật ký truy vấn thật, bộ yêu cầu được sinh tự động từ dữ liệu giữ lại, với hạt giống ngẫu '
    'nhiên cố định để mọi tác tử nhận đúng cùng một tập yêu cầu. Mỗi yêu cầu có loại, nhóm người dùng, câu hỏi '
    'bằng ngôn ngữ tự nhiên (theo mẫu tiếng Việt hoặc tiếng Anh), mục tiêu kỳ vọng và, khi cần, ràng buộc giá, '
    'danh mục hoặc danh sách loại trừ. Bảy loại yêu cầu được dùng (Bảng 4.5); việc phân nhóm người dùng và việc '
    'loại trừ theo loại được khai báo trong cấu hình (KIND_SEGMENTS). Trên validation của corpus v3, bộ yêu cầu '
    'gồm 238 mục; loại descriptive là opt-in qua file truy vấn riêng và dùng truy vấn do LLM viết từ mô tả '
    'oracle.')

# E5: answer_status / cost metrics para
insert_after('distinct_main_categories và sql_time_budget_hits', [B(
    'Bên cạnh các chỉ số trên, tầng inference còn ghi answer_status (ok, ask_user, tool_error, no_result, '
    'fallback), cờ answer_grounded (mọi khẳng định nằm trong danh sách sản phẩm đã chọn), số mã bịa '
    '(invented_ids) và chi phí mỗi yêu cầu (cost_per_request) cùng độ trễ LLM.')])

# E6: shipped configuration at end of 4.5.2
insert_after('mỗi nhóm cần lặp ít nhất 3 lần chạy', [B(
    'Cấu hình triển khai (shipped configuration) được cố định gồm các thành phần cùng bật: chưng cất đặc tả yêu '
    'cầu (distill_spec), lọc theo ngày khả dụng (availability_dates), bộ lọc loại trừ danh mục '
    '(exclude_categories), prompt lập kế hoạch v3, sửa danh mục trong đặc tả (spec_category_repair) và phản tư '
    'lập kế hoạch một vòng (reflect_rounds = 1). Mọi can thiệp khác — xếp hạng lại bằng LLM, lọc mềm, tiêm lịch '
    'sử người dùng, làm giàu văn bản, scorer học và các baseline cộng tác — đều được triển khai, đo riêng theo '
    'nguyên tắc một yếu tố và hiện ở trạng thái tắt; kết quả chi tiết ở chương 5 và Phụ lục B.')])

# =====================================================================
# CH5 EDITS
# =====================================================================

# E7a: 5.2.1 intro rewrite
replace_para('Thí nghiệm A chạy lại toàn bộ lưới cấu hình tác tử trên bundle mới',
    'Bộ đánh giá tác tử trên corpus v3 gồm 238 yêu cầu thuộc bảy loại (mục 4.4.2), chạy trên validation với '
    'eval_on, hạt giống và K = 10 cố định; mọi cấu hình được so sánh trên cùng bộ yêu cầu này. Kết quả tổng '
    'hợp trên cấu hình triển khai đang chờ chiến dịch đánh giá cuối và được để trống tại đây.')

# E7b: remove old grid caption (table replaced below)
delete_para('Bảng 54. Task success theo loại yêu cầu và cấu hình tác tử')

# E7c: rewrite "Nhận xét" para
replace_para('Nhận xét: baseline/Type1 không có cold_text',
    'Các lượt chạy tham chiếu trên cấu hình trước can thiệp cho thấy baseline/Type1 không xử lý được cold_text '
    '(không có công cụ phù hợp), planner cải thiện ambiguous và unanswerable nhờ khả năng làm rõ, còn Memory '
    'giúp personalized nhưng không cải thiện cold_text. Toàn bộ số liệu đó đo trên stack cũ — trước '
    'spec_category_repair và reflect_rounds — nên chỉ mang tính tham chiếu; kết quả cuối trên cấu hình triển '
    'khai sẽ được cập nhật khi chiến dịch đánh giá hoàn tất.')

# E7d: replace old agent grid table with placeholder paragraph
# the tbl sits right after the (rewritten) 5.2.1 intro para
bl = blocks()
grid_m = None
for i, m in enumerate(bl):
    if m.group(0).startswith('<w:p') and 'được để trống tại đây' in ptext(m.group(0)):
        for j in range(i + 1, len(bl)):
            if bl[j].group(0).startswith('<w:tbl'):
                grid_m = bl[j]
                break
        break
assert grid_m, 'grid tbl not found'
xml = xml[:grid_m.start()] + B('[Chờ chiến dịch đánh giá tổng trên cấu hình triển khai]') + xml[grid_m.end():]

# E8: 5.2.2 funnel rewrite (3 paras)
replace_para('khoảng 72,5% yêu cầu dừng ở tầng truy xuất',
    'Phân tích quỹ đạo trên các lượt chạy mới nhất cho thấy nút thắt nằm ở đầu pipeline: khoảng 72,5% sản '
    'phẩm mục tiêu không bao giờ trở thành ứng viên (chết ở tầng truy xuất), khoảng 17% bị che ở tầng pool '
    'do ranh giới thời gian (đã cải thiện nhờ availability_dates), và gần như không mục tiêu nào bị bỏ sót '
    'đến được tầng rank_input — nghĩa là phần mất mát không nằm ở bước xếp hạng.')

replace_para('Nút thắt sâu hơn là độ chính xác của đặc tả',
    'Nút thắt sâu hơn là độ lệch giữa mức độ yêu cầu và mức độ mục tiêu: các yêu cầu ở dạng danh mục ('
    '“tìm sản phẩm trong danh mục X”) trong khi mục tiêu là từng sản phẩm cụ thể; ngay cả khi dịch '
    'Việt–Anh trung thực, độ trùng token giữa truy vấn và mô tả mục tiêu chỉ khoảng 13%. Truy vấn descriptive '
    'do LLM viết đạt recall@10 xấp xỉ 0,18 so với xấp xỉ 0,000 của truy vấn campaign trên cùng bộ truy '
    'xuất — khoảng cách nằm ở nội dung truy vấn chứ không phải cơ chế.')

replace_para('Một lỗi cụ thể đã được truy vết và sửa',
    'Hai phát hiện cấu trúc bổ sung: (i) planner lập kế hoạch một lượt nên không nhìn thấy nội dung item — '
    'khoảng 125/191 kế hoạch trượt của loại descriptive bỏ qua RankTool (trình bày theo độ phổ biến thô) và '
    '95,8% mục tiêu bị miss không xuất hiện trong output của bất kỳ tool nào, do đó mọi biến thể làm giàu '
    'văn bản đều không thể chạm tới planner; (ii) bài toán next-item có sàn entropy nội tại — popularity đạt '
    'recall@10 = 0,0077 trên 50.000 người dùng validation — nên hit rate thấp trên các loại gợi ý đo độ khó '
    'của tác vụ chứ không hẳn lỗi tác tử. Tổng hợp lại, nút thắt của hệ thống gợi ý tác tử trên danh mục quy '
    'mô thực là độ chính xác của đặc tả yêu cầu — không phải truy xuất hay xếp hạng.')

# E9: 5.2.3 rewrite — intro + progression table + summary paras
replace_para('Mục này tổng hợp các can thiệp A/B (Thí nghiệm F–K)',
    'Mục này báo cáo các can thiệp đo theo nguyên tắc một yếu tố, tập trung vào loại yêu cầu khó nhất — '
    'descriptive (truy vấn do LLM viết từ mô tả oracle của sản phẩm giữ lại; n = 196 mục tiêu, 348 '
    'request/lượt chạy, mọi lượt so trên cùng bộ). Bảng 5.4 ghi tiến trình task_success khi lần lượt bật hai '
    'can thiệp sửa tầng đặc tả.')

# insert progression table + caption after the intro para
tbl_template = None
cap_i = None
bl = blocks()
for i, m in enumerate(bl):
    if m.group(0).startswith('<w:p') and 'Bảng 52.' in ptext(m.group(0)):
        cap_i = i
        break
assert cap_i
for j in range(cap_i - 1, -1, -1):
    if bl[j].group(0).startswith('<w:tbl'):
        tbl_template = bl[j].group(0)
        break
assert tbl_template
prog_tbl = make_tbl(tbl_template, [
    ['Cấu hình', 'task_success', 'Ghi chú'],
    ['Nền (repair OFF, reflect OFF)', '0,480', 'baseline mục tiêu-aware đầu tiên'],
    ['+ spec_category_repair', '0,587', '+10,7 điểm phần trăm'],
    ['+ reflect_rounds (triển khai)', '0,837', '+25 điểm phần trăm — cấu hình mặc định'],
    ['Nhạy nhiệt độ 0,7', '0,806', 'trong nhiễu so với 0,837'],
], ncols=3)
insert_after('mọi lượt so trên cùng bộ', [prog_tbl, tbl_caption('Bảng 5.4. Tiến trình task_success trên loại descriptive theo các can thiệp')])

# replace remaining old intervention paras (891-900) with summary paras
old_anchors = [
    'Sửa prompt baseline (F):',
    'Chiến lược lọc (F):',
    'Scorer và hợp nhất ứng viên (G):',
    'availability_dates (H):',
    'distill_spec (I):',
    'combined (J):',
    'descriptive kind (K):',
    'user_history_context (N):',
    'vi_translate_mode=llm (O):',
    'LLM rerank stage (R):',
]
for a in old_anchors:
    delete_para(a)

insert_after('Bảng 5.4. Tiến trình task_success trên loại descriptive theo các can thiệp', [
    B('Bốn can thiệp được giữ trong cấu hình triển khai (mục 4.5.2) đều tác động lên tầng đặc tả và độ khả '
      'dụng theo thời gian: distill_spec, availability_dates, spec_category_repair và reflect_rounds; prompt '
      'v3 và lọc exclude_categories đi kèm. Riêng hai can thiệp cuối nâng task_success loại descriptive từ '
      '0,480 lên 0,837 (Bảng 5.4); kiểm tra nhạy nhiệt độ 0,7 cho 0,806 — trong nhiễu.'),
    B('Mọi hướng còn lại đều được triển khai, đo riêng và đóng (danh mục đầy đủ ở Phụ lục B.1, cơ chế ở '
      'Phụ lục B.3): LLM rerank stage cho kết quả âm trên cả hai protocol gồm bốn biến thể giao diện; '
      'SoftFilterTool âm qua hai lượt lặp độc lập; user_history_context âm; làm giàu văn bản (features, '
      'description, review) làm giảm recall (0,639 → 0,529 ở recall@200); scorer học, hybrid và union ứng '
      'viên không vượt baseline; dịch LLM trung lập so với cầu nối từ điển; nhiệt độ planner 0,7 không tạo '
      'khác biệt có ý nghĩa.'),
])

# =====================================================================
# 5.3 edits
# =====================================================================
replace_para('Union ứng viên đa nguồn không làm tăng recall trong phạm vi tác tử',
    'Union ứng viên đa nguồn không làm tăng recall trong phạm vi tác tử (Thí nghiệm G) — phù hợp với quan '
    'sát fused chỉ vượt bm25 khoảng 0,7–1,6 điểm Recall@100 tuyệt đối; lợi ích chính của đa nguồn nằm ở '
    'phủ sóng theo phân đoạn hơn là tổng recall. Lọc danh mục và scorer học đều âm tính hoặc không đồng '
    'đều khi áp đại trà; đóng góp dương rõ nhất đến từ nhóm can thiệp tầng đặc tả yêu cầu — distill_spec, '
    'availability_dates, spec_category_repair và reflect_rounds, vốn nâng task_success loại descriptive '
    'từ 0,480 lên 0,837 — chứ không phải ở mô hình gợi ý.')

replace_para('Memory: so sánh planner với planner có Memory trên cùng bộ yêu cầu',
    'Memory và các phương pháp dùng lịch sử người dùng: tiêm lịch sử (user_history_context), profile tổng '
    'hợp kiểu MemRec và biến thể rerank kèm profile đều cho kết quả âm hoặc không cải thiện. Nguyên nhân cấu '
    'trúc là median lịch sử nhân quả của người dùng chỉ bằng 1 — so với khoảng 28 của các benchmark đã công '
    'bố — nên điều kiện tiên quyết của các phương pháp này không tồn tại trong miền mua sắm không thường xuyên '
    '(số liệu so sánh ở Phụ lục B.5).')

replace_para('Reflection: so sánh số vòng reflection bằng 0 và bằng 1',
    'Reflection: reflect_rounds = 1 — planner tự lập lại kế hoạch sau bước lỗi — là can thiệp cho cải thiện '
    'lớn nhất trên loại khó nhất: task_success descriptive tăng 25 điểm phần trăm (0,587 → 0,837), được kích '
    'hoạt trên 64/196 request descriptive và chuyển các trường hợp lỗi dây chuyền thành thành công. Đây cũng '
    'là giá trị mặc định trong cấu hình tác tử nhưng bị mọi overlay đánh giá cũ tắt, nên các số liệu trước '
    'đây đánh giá thấp cấu hình thực tế.')

# =====================================================================
# 5.5 edits
# =====================================================================
replace_para('Tầng tác tử: lưới cấu hình đã chạy lại trên bundle mới với chỉ số đã sửa',
    'Tầng tác tử: lưới cấu hình đã chạy lại trên bundle mới với chỉ số đã sửa; cấu hình triển khai đạt '
    'task_success 0,837 trên loại khó nhất (descriptive) sau spec_category_repair và reflect_rounds, '
    'trong khi các loại yêu cầu chuẩn đạt 0,85–1,00 trên bộ đánh giá; đánh giá nhiều lượt, judge mức claim '
    'và benchmark thành phần đã triển khai; chiến dịch tổng trên cấu hình triển khai đang chờ.')

replace_para('Nút thắt đặc tả yêu cầu: Recall@10 của campaign request text',
    'Nút thắt đặc tả yêu cầu đã được thu hẹp mạnh (0,480 → 0,837 trên loại descriptive) nhưng chưa triệt để: '
    'phần dư chủ yếu do timeout SQL của FilterTool và miss ở tầng truy xuất; vẫn cần đặc tả giàu ngữ nghĩa '
    'hơn hoặc cơ chế hỏi lại chủ động.')

replace_para('Loại descriptive đạt task_success khoảng 0,40',
    'Loại descriptive là loại khó nhất: sau hai can thiệp sửa đặc tả đạt 0,837, vẫn thấp hơn các loại chuẩn; '
    'scorer học và lọc danh mục áp đại trà chưa vượt baseline.')

# new 5.5.4: threats + bottom line, inserted before KẾT LUẬN
insert_after('các campaign cũ chỉ mang tính tham chiếu định tính', [
    heading(3, 'Giới hạn thực nghiệm và kết luận đánh giá'),
    B('Giới hạn thực nghiệm cần nêu khi diễn giải: (1) độ lệch giữa mức độ yêu cầu và mục tiêu là mối đe dọa '
      'lớn nhất — được giảm thiểu bằng truy vấn descriptive oracle và chỉ số spec_*; (2) sàn entropy nội '
      'tại khiến hit rate của các loại gợi ý không phân biệt được “tác tử sai” với “tác vụ bất khả thi” — '
      'task_success là chỉ số hành vi trung thực; (3) mọi thí nghiệm dùng một mô hình LLM, nhiệt độ 0 và '
      'một seed mỗi arm — nhiễu run-to-run khoảng 10–15 điểm phần trăm ở các loại ít mẫu nên khác biệt '
      'dưới 5 điểm phần trăm coi như nhiễu; (4) yêu cầu đánh giá là tiếng Việt còn truy vấn planner khoảng '
      '96% là tiếng Anh — bất đối xứng này được ghi nhận riêng; (5) protocol pool chỉ phủ khoảng 28% mục '
      'tiêu nên luôn báo kèm targets_in_pool; (6) các caveat hạ tầng (lỗi crash, chiến dịch trên stack cũ, '
      'chính sách price_visible phi nhân quả) được liệt kê đầy đủ ở Phụ lục B.7.'),
    B('Kết luận chương: nút thắt của gợi ý tác tử trên danh mục quy mô thực là đặc tả yêu cầu chứ không '
      'phải truy xuất hay xếp hạng — 72,5% mục tiêu không trở thành ứng viên vì yêu cầu mức danh mục không '
      'xác định được mục tiêu mức sản phẩm. Các sửa đổi đúng tầng đã được triển khai — chưng cất đặc tả, '
      'khả dụng theo thời gian, lọc loại trừ, độ ưu tiên prompt, sửa danh mục đặc tả và phản tư planner — '
      'nâng task_success loại khó nhất từ 0,480 lên 0,837; mọi hướng thay thế (làm giàu văn bản, scorer '
      'học, thay thế bằng lọc cộng tác, xếp hạng lại LLM qua bốn biến thể giao diện, tiêm lịch sử, profile '
      'người dùng) đều được triển khai, đo và đóng. Khoảng trống còn lại là entropy next-item nội tại cộng '
      'trần khả kiến danh mục — được định lượng trung thực — và bản thân miền dữ liệu (mua không thường '
      'xuyên, median lịch sử = 1) giải thích tại sao các phương pháp bộ nhớ không thể chuyển giao từ các '
      'benchmark nhiều review mà chúng được xây dựng.'),
])

# =====================================================================
# KET LUAN edits
# =====================================================================
replace_para('Kết quả thực nghiệm chỉ ra ba nhóm cải tiến đã kiểm chứng',
    'Kết quả thực nghiệm chỉ ra ba nhóm cải tiến đã kiểm chứng: (i) truy xuất đa nguồn hợp nhất với chỉ mục '
    'ANN và BM25 tối ưu cải thiện Recall@100 có ý nghĩa thống kê trên cả validation và test, kèm độ trễ p95 '
    'không quá 0,50 giây; (ii) lớp xếp hạng học (ltr_reranker) và scorer kết hợp cải thiện NDCG@10 tới hơn '
    'gấp đôi so với baseline; (iii) cầu nối truy vấn tiếng Việt nâng chất lượng truy xuất cold từ khoảng '
    '0,08 lên 0,80 NDCG@10. Ở tầng tác tử, các can thiệp đúng tầng đặc tả yêu cầu — chưng cất đặc tả, sửa '
    'danh mục đặc tả và phản tư lập kế hoạch — nâng task_success trên loại khó nhất (descriptive) từ 0,480 '
    'lên 0,837; các loại yêu cầu chuẩn đạt 0,85–1,00 trên bộ đánh giá.')

replace_para('Đồng thời, thực nghiệm xác định nút thắt chính của hệ thống nằm ở độ chính xác',
    'Đồng thời, chẩn đoán phễu cho thấy nút thắt nằm ở độ chính xác của đặc tả yêu cầu — khoảng 72,5% sản '
    'phẩm mục tiêu không trở thành ứng viên — chứ không ở truy xuất hay xếp hạng; phần lớn nút thắt này đã '
    'được xử lý bằng sửa danh mục đặc tả và phản tư lập kế hoạch, còn lại là sàn entropy next-item, trần '
    'catalog-cold khoảng 17% và sai số thống kê của các loại ít mẫu. Đây là các giới hạn về dữ liệu và độ '
    'tin cậy thống kê chứ không phải lỗi kiến trúc.')

replace_para('Nhìn chung, đồ án đã chứng minh tính khả thi của kiến trúc Agentic RAG',
    'Nhìn chung, đồ án đã chứng minh tính khả thi của kiến trúc Agentic RAG cho gợi ý sản phẩm: phân vai giữa '
    'LLM và công cụ chuyên biệt kiểm soát được rủi ro ảo giác, hệ thống đánh giá nhiều tầng truy vết được '
    'lỗi theo từng giai đoạn, và các can thiệp đúng tầng (đặc tả yêu cầu, khả dụng theo thời gian, lọc loại '
    'trừ) cho cải thiện lớn hơn nhiều so với thay đổi mô hình gợi ý. Mọi hướng thay thế — xếp hạng lại bằng '
    'LLM (bốn biến thể giao diện), tiêm lịch sử người dùng, profile người dùng, làm giàu văn bản, scorer '
    'học — đều được triển khai, đo và đóng, phù hợp với nhận định miền dữ liệu mua không thường xuyên '
    '(median lịch sử = 1) không có điều kiện tiên quyết cho các phương pháp đó. Giao thức đánh giá của đồ '
    'án (toàn catalog, chia thời gian, che nhân quả, chỉ mua được xác minh) cũng chặt hơn các đánh giá '
    'agent đã công bố — bảng so sánh và lưu ý tương thích trình bày ở Phụ lục B.6. Hướng phát triển tiếp '
    'theo là đặc tả yêu cầu giàu ngữ nghĩa hơn, truy vấn và người dùng thật, và chiến dịch đánh giá tổng '
    'trên cấu hình triển khai để củng cố kết luận thống kê.')

# =====================================================================
# PHU LUC B — appended before final sectPr paragraph
# =====================================================================
# locate last paragraph containing sectPr
last_sect = None
for m in blocks():
    if m.group(0).startswith('<w:p') and '<w:sectPr' in m.group(0):
        last_sect = m
assert last_sect, 'final sectPr para not found'

def pagebreak_para():
    p = clean(_t['body'])
    # strip all text runs, keep pPr; insert a page-break run
    p = re.sub(r'<w:r>.*?</w:r>', '', p, flags=re.S)
    br = '<w:r><w:br w:type="page"/></w:r>'
    # insert before closing </w:p>
    return p[:p.rfind('</w:p>')] + br + '</w:p>'

app = []
app.append(heading(1, 'PHỤ LỤC B. KẾT QUẢ THỰC NGHIỆM CHI TIẾT'))
app.append(B('Phụ lục này trình bày chi tiết các bằng chứng đánh giá được tóm tắt trong chương 5: danh mục '
             'đầy đủ các can thiệp (B.1), lý do chọn miền dữ liệu và so sánh với tài liệu (B.2), cơ chế thất '
             'bại của xếp hạng lại bằng LLM (B.3), chẩn đoán loại descriptive và sự cố chất lượng dữ liệu '
             '(B.4), mật độ lịch sử người dùng so với benchmark đã công bố (B.5), đánh giá tương đương tài '
             'liệu trên pool ứng viên (B.6), và các caveat hạ tầng cùng giới hạn còn lại (B.7). Mọi con số '
             'trong phụ lục truy vết được về file metrics.json của từng lượt chạy.'))

# ---- B.1 ledger ----
app.append(heading(2, 'B.1. Danh mục đầy đủ các can thiệp thực nghiệm'))
app.append(B('Bảng B.1 liệt kê toàn bộ 24 can thiệp đã triển khai và đo, mỗi can thiệp so với cấu hình tốt '
             'nhất tại thời điểm đo theo nguyên tắc một yếu tố. “Âm” nghĩa là không cải thiện hoặc làm giảm '
             'chất lượng; “đóng” nghĩa là hướng này không được triển khai tiếp.'))
ledger_rows = [
    ['#', 'Can thiệp', 'Kết quả'],
    ['1', 'FilterTool luôn-bật theo danh mục (prompt F3)', 'Âm — task_success 0,589 so với 0,679; spec_precision +0,335 nhưng làm hại similar'],
    ['2', 'Danh mục suy ra bằng embedding kNN (F5)', 'Âm cả hai biến thể — danh mục đoán làm nhiễu pool lọc'],
    ['3', 'Scorer học (mode: learned)', 'Âm — cứu offline không tương đương chất lượng thực'],
    ['4', 'HybridScorer w = 4,0', 'Hỗn hợp — task_success tăng nhưng target_reachable giảm; giữ baseline'],
    ['5', 'Hợp nhất ứng viên (union pools)', 'Chạy được nhưng không tăng recall — pooling không tạo ra recall'],
    ['6', 'Baseline ItemKNN / BPR-MF / popularity', 'Popularity r@10 0,0077 > itemknn 0,0055 > bpr 0,0054 — đóng track CF'],
    ['7', 'Phát lại truy vấn planner (budget 500)', 'Không phải nút thắt — 5/464 request-run có thêm mục tiêu'],
    ['8', 'Kiểm toán truy xuất VI + dịch', 'Truy vấn planner ~96% đã là tiếng Anh; VI là vấn đề đường demo'],
    ['9', 'Sửa SQL FilterTool (EXISTS → IN-subquery)', 'Đã sửa — timeout 38,6s còn 0,37s'],
    ['10', 'Popularity nhân quả Q18 (rating_number → train count)', 'Đã sửa — trước đây bị NULL che tín hiệu tốt nhất'],
    ['11', 'distill_spec (trích đặc tả bằng LLM → prompt planner)', 'Dương — BẬT: cold_text 0,15 → 1,00; unanswerable giữ 1,00'],
    ['12', 'availability_dates (Date First Available)', 'Dương — BẬT: cold_text +35 điểm %, personalized +30 điểm %; exclusion −7,5 điểm % là nhiễu lấy mẫu đã chứng minh'],
    ['13', 'Lọc exclude_categories + sửa prompt', 'Dương — ĐÃ SHIP: exclusion task_success → 1,000 (v3), hết timeout'],
    ['14', 'Prompt v3 (độ ưu tiên làm rõ)', 'Dương — ĐÃ SHIP: arm tốt nhất cho descriptive'],
    ['15', 'Làm giàu tài liệu: features/description/review vào embedding', 'Âm mọi kênh — loãng dense (Δsim −0,03…−0,06), bm25 recall@200 0,639 → 0,529, chỉ ~1–2% tín hiệu token mới'],
    ['16', 'Làm sạch tiêu đề quảng cáo', 'Bỏ qua — token promo chỉ 0,03% tiêu đề, rủi ro collateral cao'],
    ['17', 'LLM rerank stage (gpt-5.5 trên ứng viên thật)', 'Âm ×2 — xem B.3'],
    ['18', 'user_history_context (tiêu đề lịch sử → prompt planner)', 'Âm — xem B.5'],
    ['19', 'spec_category_repair (sửa danh mục đặc tả lượt 2)', 'Dương — ĐÃ SHIP: descriptive 0,480 → 0,587, category_unverified 107 → 2, clarify 9,7% → 3,1%'],
    ['20', 'reflect_rounds = 1 (planner tự sửa)', 'Dương — MẶC ĐỊNH BẬT: descriptive 0,587 → 0,837 (+25 điểm %); trước đây bị mọi overlay tắt'],
    ['21', 'Chính sách price_visible', 'Dương — mở loại constrained (trước là dead code do giá bị NULL); n = 40, task_success/constraint_satisfaction 0,925; gắn nhãn phi nhân quả'],
    ['22', 'soft_filter + relax_on_empty (×2 lượt)', 'Âm — giữ TẮT: descriptive 0,648 / 0,551 so với 0,587 baseline; n_steps +~1'],
    ['23', 'listwise_itemmem rerank (itemknn text phía ứng viên)', 'Hiểu cơ chế, giữ TẮT — thắng dense personalized 76,6% so với ~61% nhưng thua sparse 26,9% so với ~33%'],
    ['24', 'Nhiệt độ planner 0,7 (so với 0,0)', 'Trung lập — descriptive 0,806 so với 0,837 (−3,1 điểm %, trong nhiễu)'],
]
app.append(make_tbl(tbl_template, ledger_rows, ncols=3))
app.append(tbl_caption('Bảng B.1. Danh mục 24 can thiệp thực nghiệm và verdict'))
app.append(B('Cấu hình triển khai = các dòng 11–14, 19, 20 cùng bật (reflect_rounds vốn là mặc định trong '
             'cấu hình tác tử); dòng 21 là biến thể chính sách đánh giá chứ không phải cờ runtime; mọi mục '
             'còn lại ở trạng thái tắt/mặc định.'))

# ---- B.2 domain selection ----
app.append(heading(2, 'B.2. Lý do chọn miền dữ liệu và so sánh với tài liệu'))
app.append(B('Mục này giải thích (a) tại sao corpus gộp đúng ba miền Video_Games + Toys_and_Games + '
             'Electronics, và (b) vị thế của lựa chọn này so với các hệ gợi ý tác tử đã công bố — hầu hết '
             'đều dùng benchmark một miền, nhiều review.'))
app.append(heading(3, 'B.2.1. Tại sao gộp miền'))
app.append(B('Mục tiêu thiết kế là mô phỏng trải nghiệm thương mại điện tử thực: người mua không chỉ lướt '
             'một danh mục Amazon — họ di chuyển qua điện tử, đồ chơi và game trong cùng một phiên với cùng '
             'tài khoản. Catalog một miền không diễn đạt được điều này: các yêu cầu mức danh mục (“tìm quà '
             'dưới 30 USD”) chỉ có nghĩa khi các miền va chạm trong một catalog, và lịch sử người dùng xuyên '
             'miền là quy luật chứ không phải ngoại lệ. Điều này đặt ra câu hỏi sắc hơn: tại sao đúng ba '
             'miền này chứ không phải tất cả khoảng 30 miền của Amazon Reviews 2023? Câu trả lời là độ trùng '
             'người dùng — một phép gộp chỉ là catalog đa miền thực sự khi cùng người dùng xuất hiện ở nhiều '
             'miền; các miền có quần thể người dùng rời nhau chỉ là những catalog không liên quan được ghép '
             'lại.'))
app.append(heading(3, 'B.2.2. Độ trùng người dùng là có thật và đã định lượng'))
app.append(B('Từ dữ liệu tương tác đã làm sạch: tổng người dùng train là 18.743.004; trong đó 3.794.676 '
             'người dùng (20,25%) hoạt động ở hơn một miền. Cơ sở định danh là mã reviewer Amazon ở mức tài '
             'khoản — cùng mã nghĩa là cùng một người (không có bằng chứng va chạm; điểm đánh giá trung bình '
             'theo miền nhất quán 4,21/4,20/4,40). Như vậy cứ 5 người dùng thì có 1 người thực sự mua sắm '
             'xuyên các miền đã chọn — phép gộp phản ánh hành vi đa miền thật chứ không phải artifact.'))
app.append(B('Phép gộp còn tạo ra một hiện tượng đo được đáng báo cáo: trong số người dùng đánh giá, 38,6% '
             'có lịch sử đa miền; trung bình 26,9% lịch sử train của một người dùng nằm ngoài miền của yêu '
             'cầu; và 28 yêu cầu có miền mục tiêu là miền thiểu số trong lịch sử. Ô nhiễm lịch sử xuyên miền '
             'là một nhiễu thật mà đồ án ghi nhận thay vì giấu — và các bài một miền không bao giờ gặp.'))
app.append(heading(3, 'B.2.3. Tại sao đúng ba miền này'))
app.append(make_tbl(tbl_template, [
    ['Miền', 'Số sản phẩm catalog', 'Vai trò trong thiết kế'],
    ['Electronics', '1.535.611', 'Giá trị cao, chu kỳ cân nhắc dài — review thưa trên mỗi sản phẩm, phương sai giá lớn; gây áp lực lên xử lý giá/ràng buộc'],
    ['Toys_and_Games', '855.903', 'Mua quà/không thường xuyên — chế độ median-1-history; tạo ra phát hiện thưa người dùng thay vì giả định nó'],
    ['Video_Games', '129.039', 'Mật độ review cao nhất — đầu “dễ” của phổ; cho catalog một miền neo tín hiệu cao'],
], ncols=3))
app.append(tbl_caption('Bảng B.2. Ba miền được gộp và vai trò thiết kế'))
app.append(B('Cùng nhau chúng trải dài phổ chu kỳ mua hàng: hàng số review thường xuyên → quà mua không '
             'thường xuyên → mua giá trị cao có cân nhắc. Sự không đồng nhất này khiến phép đo mật độ lịch '
             'sử (median lịch sử nhân quả = 1) là thuộc tính của hỗn hợp miền chứ không phải tai nạn của bộ '
             'lọc một benchmark. Quy mô catalog sau gộp: 2.637.776 sản phẩm (2.520.553 có first_seen_ts) — '
             'lớn hơn một đến hai bậc so với mọi catalog đánh giá agent đã công bố (RecMind Beauty ≈ 22 '
             'nghìn; ItemRAG/InteRecAgent dùng các lát một miền nhỏ). Giới hạn trung thực: 3 trên khoảng 30 '
             'miền là giới hạn thực tiễn tính toán/lưu trữ, không phải khẳng định tối ưu — kho SQLite đã '
             '4,5 GB và mỗi miền thêm vào nhân thời gian pipeline, huấn luyện ItemKNN và chi phí đánh giá.'))
app.append(heading(3, 'B.2.4. So sánh miền dữ liệu với tài liệu'))
app.append(B('Bảng B.3 tổng hợp miền, phiên bản dữ liệu, mật độ lịch sử và protocol của các hệ agentic đã '
             'công bố (chỉ gồm các bài đọc được toàn văn).'))
app.append(make_tbl(tbl_template, [
    ['Hệ thống', 'Dữ liệu / miền', 'Amazon', 'Catalog', 'Mật độ lịch sử', 'Protocol'],
    ['RecMind', 'Amazon Beauty (+Sports, Toys một số tác vụ), Yelp', '2018', '~22k', 'lọc ≥5 tương tác', 'pool 100'],
    ['ItemRAG', 'Amazon Beauty, Toys&Games, Sports, Arts&Crafts', '“latest” (có thể 2023, chưa xác minh)', 'lát nhỏ', 'dày', 'pool 10'],
    ['MemRec / InstructRec', 'Amazon Books, Movietv, Goodreads, Yelp', 'chưa xác minh (trước 2023)', 'nhỏ', 'trung bình ~28 mục lịch sử', 'pool 10 / list cho sẵn'],
    ['AgentCF++', 'Amazon Books, CDs&Vinyl, Movies, Video Games', '2014', 'nhỏ', 'lọc ≥10 tương tác', 'pool 10'],
    ['InteRecAgent', 'Amazon Beauty/Games, Steam, MovieLens-10M, Reddit', 'chưa xác minh', 'nhỏ', 'theo phiên', 'retrieval R@5 toàn catalog + rank pool-20'],
    ['ECPO', 'Amazon Game, Book', '2023 (duy nhất xác nhận)', 'nhỏ', 'mô phỏng đa lượt', 'mô phỏng'],
    ['RAH / BiLLP / T-PRA', 'Amazon Books/Movies/Games + khác', '2018', 'nhỏ', 'môi trường tuần tự', 'return môi trường, không top-k'],
    ['Đồ án này', 'Video_Games + Toys_and_Games + Electronics gộp', '2023', '2,64 triệu', 'median 1 (trung bình 2,5)', 'toàn catalog + chia thời gian nhân quả'],
], ncols=6))
app.append(tbl_caption('Bảng B.3. Miền dữ liệu và protocol của các hệ agentic đã công bố'))
app.append(B('Bốn điều so sánh cho thấy: (1) Độ phủ miền là riêng của đồ án — Electronics, miền lớn nhất, '
             'không xuất hiện trong bất kỳ đánh giá agent đã công bố nào trên corpus xác minh được; đánh '
             'giá đa miền gộp vắng mặt hoàn toàn trong tài liệu — các bài dùng nhiều miền đều giữ chúng '
             'thành benchmark riêng, không bao giờ một catalog. (2) Độ mới dữ liệu — chỉ ECPO xác nhận '
             'Amazon Reviews 2023; đa số bài trên snapshot 2014/2018; đồ án là mới nhất và duy nhất có '
             'protocol thời gian sạch. (3) Mật độ lịch sử là trục ẩn — mọi phương pháp memory/profile đã '
             'công bố được đánh giá nơi người dùng có ~10–28 tương tác, còn median của đồ án là 1 — điều '
             'kiện tiên quyết đó không tồn tại trong catalog mua không thường xuyên, nên kết quả dương của '
             'họ không tái lập được ở đây theo cấu trúc. (4) Độ chặt protocol chống lại đồ án — không bài '
             'nào dùng chia train→val→test theo thời gian với che phủ nhân quả; “toàn catalog” của '
             'InteRecAgent là snapshot tĩnh nơi giá/độ phổ biến rò rỉ tự do. Vì vậy số tuyệt đối không so '
             'sánh trực tiếp được — đồ án báo cáo song song chỉ số giới hạn pool đúng vì bất đối xứng này.'))
app.append(B('Lưu ý so sánh hai chiều: protocol chặt hơn và hỗn hợp miền khó hơn khiến số tuyệt đối của đồ '
             'án trông kém hơn các bài đã công bố — đó là đặc điểm của đánh giá chứ không phải khuyết điểm '
             'của hệ thống. Khẳng định công bằng là tương đối: trong cùng protocol, các sửa đổi đã đo '
             '(sửa đặc tả, phản tư) và các hướng đã đóng (rerank, memory) là kết quả A/B nhất quán nội tại.'))

# ---- B.3 rerank autopsy ----
app.append(heading(2, 'B.3. Phẫu thuật cơ chế: tại sao xếp hạng lại bằng LLM thất bại'))
app.append(B('Mục này giải thích cơ chế đứng sau verdict âm của LLM rerank (Phụ lục B.1 dòng 17): chẩn đoán '
             'trên 48 sampled pool (pool100_uniform, seed 0) với đầy đủ chi tiết từng ứng viên — điểm LLM + '
             'lý do, prior_score của itemknn, độ phổ biến thật (rating_number), và hạng mục tiêu giữ lại '
             'dưới mỗi ranker — cho ba biến thể giao diện prompt trên cùng các pool.'))
app.append(make_tbl(tbl_template, [
    ['Biến thể', 'Thay đổi so với bản production', ''],
    ['pointwise', 'LLMReranker production, chấm điểm 0–1 từng ứng viên', ''],
    ['listwise', 'Ép xếp hạng best-first {"ranking": [...]} (bỏ thang 0–1); seed ASIN → tiêu đề/thương hiệu/danh mục; hiện reviews= (rating_number) mỗi ứng viên; collaborative_prior diễn giải lại là “tín hiệu mạnh — tin trừ khi văn bản mâu thuẫn”', ''],
    ['listwise_profile', 'listwise + profile sở thích người dùng kiểu memrec (danh mục/thương hiệu/dải giá/điểm đánh giá chính, tổng hợp từ 50 tương tác fit gần nhất)', ''],
    ['listwise_itemmem', 'listwise + văn bản itemmem phía ứng viên: tiêu đề của 5 láng giềng itemknn (fit-split) mỗi ứng viên — tín hiệu CF dịch sang ngôn ngữ item, không cần lịch sử người dùng', ''],
], ncols=2))
app.append(tbl_caption('Bảng B.4. Các biến thể giao diện của LLM reranker'))
app.append(B('Kết quả trên cùng 89 mục tiêu giữ lại (top-10 của LLM so với baseline):'))
app.append(make_tbl(tbl_template, [
    ['Ranker', 'LLM/itemknn top-1', 'Top-10', 'Hạng median mục tiêu', 'Spearman(LLM, prior)'],
    ['pointwise (production)', '4/89', '26/89 (29%)', '27', '−0,45'],
    ['listwise', '4/89', '22/89 (25%)', '32', '−0,45'],
    ['listwise_profile', '3/89', '21/89 (24%)', '31', '−0,45'],
    ['itemknn', '4/89', '29/89 (33%)', '18', '—'],
    ['popularity', '6/89', '31/89 (35%)', '17', '—'],
], ncols=5))
app.append(tbl_caption('Bảng B.5. Kết quả ba biến thể giao diện trên cùng pool'))
app.append(B('Năm cơ chế thất bại được xác định: (1) Nén điểm — điểm LLM trung bình 0,11 vì prompt neo '
             '“1,0 = khớp hoàn hảo” và trên pool ngẫu nhiên không gì đạt, nên LLM neo mọi thứ gần 0 và xếp '
             'hạng do nhiễu; định dạng listwise không sửa được. (2) Phản tương quan với tín hiệu đang hiệu '
             'quả — Spearman(điểm LLM, prior) = −0,45: LLM hệ thống ưu tiên sản phẩm mà prior cộng tác xếp '
             'thấp; dặn “hãy tin prior” trong prompt không đổi tương quan vì LLM không diễn giải được một '
             'số float là bằng chứng hành vi. (3) Mù độ phổ biến — top-10 của LLM có rating_number trung vị '
             '29 so với 178 của mục tiêu: nó chọn sản phẩm ngách, mô tả hay, giá cao; người dùng thực tế '
             'mua đồ phổ biến — “trông như sản phẩm tốt” ≠ “thứ người ta mua”. (4) Lập luận khớp nghĩa đen '
             'so với mục tiêu hành vi — rationale cho thấy LLM giải bài toán khớp văn bản trong khi kết quả '
             'được chấm là lượt mua tiếp theo đặc thù chỉ dữ liệu tương tác mã hóa được. (5) Lỗi giao diện '
             '(đã tìm và sửa): seed_item_id hiển thị là ASIN mờ; mọi biến thể sau đều resolve về '
             'tiêu đề/thương hiệu/danh mục — không hiệu quả đo được, xác nhận thâm hụt không phải do thiếu '
             'trường.'))
app.append(B('So sánh với memrec: memrec dùng cùng định dạng chấm điểm pointwise nhưng prompt của nó mang '
             'tín hiệu cộng tác dưới dạng ngôn ngữ tự nhiên — các facet “User Preferences” kèm điểm tin cậy '
             'và văn bản memory từng item; ablation vanilla_mode (không memory) tồn tại chính vì tác giả '
             'biết ngữ cảnh CF là thứ làm reranking hoạt động. Biến thể listwise_profile của đồ án kiểm '
             'tra nửa phía người dùng của ý tưởng này — và gần như rỗng: chỉ 4/48 case có ≥5 item lịch sử '
             'dùng được, không có khối hành vi để tóm tắt.'))
app.append(B('Thí nghiệm đối chứng lát người dùng dày: 64 case bổ sung trên người dùng có ≥15 tương tác '
             'fit nhân quả (median lịch sử 19, max 55), cùng template yêu cầu. Kết quả top-10:'))
app.append(make_tbl(tbl_template, [
    ['Ranker', 'Lát thưa top-10 (89 mục tiêu)', 'Lát dày top-10 (154 mục tiêu)', 'Hạng median lát dày'],
    ['LLM listwise', '24,7%', '51,3%', '8,5'],
    ['LLM listwise+profile', '24,7%', '44,8%', '11,0'],
    ['itemknn', '32,6%', '60,4%', '5,0'],
    ['popularity', '34,8%', '62,3%', '4,5'],
], ncols=4))
app.append(tbl_caption('Bảng B.6. Đối chứng lát lịch sử dày'))
app.append(B('Kết luận: PARTIAL — sẵn có lịch sử tăng gần gấp đôi hit rate top-10 của LLM, nghĩa là một '
             'phần thâm hụt là artifact lịch sử bị bóp; nhưng baseline CF cải thiện nhiều hơn dưới lịch sử '
             'dày (popularity 34,8 → 62,3%), nên vẫn còn khoảng ~9–11 điểm % không giải thích được bằng '
             'cold-start. Trên yêu cầu personalized LLM hòa baseline (62,3% so với 61,0%/62,3%); trên '
             'similar vẫn thua (40% so với ~60%). Profile tổng hợp làm giảm ngay cả khi lịch sử dày '
             '(44,8% < 51,3%) — user_context 10 tiêu đề đã mang tín hiệu, thống kê facet làm loãng nó.'))
app.append(B('Biến thể cuối — itemmem phía ứng viên: thêm also_bought= là tiêu đề của 5 láng giềng '
             'itemknn (fit-split) cho mỗi ứng viên — tín hiệu CF dịch sang ngôn ngữ item, không cần lịch '
             'sử người dùng. Trên cùng pool dày: LLM+itemmem đạt top-10 64,5% (median 5,5), vượt popularity '
             '62,5% và itemknn 60,5% — chiến thắng LLM đầu tiên so với CF, đến hoàn toàn từ personalized '
             '(76,6% so với ~61%; similar vẫn thua 52% so với ~61%). Đối chứng lát thưa: 26,9% so với '
             '32,6%/34,8% — vẫn lỗ ròng nơi ngữ cảnh người dùng mỏng.'))
app.append(B('Verdict cho luận văn: LLM reranking được đánh giá dưới hai protocol (1.160 sampled pool + '
             '86 quỹ đạo thật), bốn biến thể giao diện và lát đối chứng lịch sử dày. Các cơ chế memory phía '
             'người dùng (tiêu đề thô, profile tổng hợp) bị bóp bởi lịch sử nông của miền này; item memory '
             'phía ứng viên — biến thể duy nhất không cần lịch sử người dùng — thắng quyết định trên '
             'personalized dày nhưng vẫn lỗ ròng trên phân phối thưa đầy đủ. LLM rerank chỉ thêm giá trị '
             'nơi tồn tại ngữ cảnh văn bản phía người dùng; hệ thống giữ pipeline retrieve→rank đơn giản '
             'hơn.'))

# ---- B.4 descriptive autopsy + data-quality incident ----
app.append(heading(2, 'B.4. Chẩn đoán loại descriptive và sự cố chất lượng dữ liệu'))
app.append(B('Trong 86 yêu cầu descriptive của v3_baseline/exp_1 có 51 yêu cầu thất bại task_success; mỗi '
             'trường hợp được truy vết đến tầng xa nhất đạt được:'))
app.append(make_tbl(tbl_template, [
    ['Tầng', 'Số ca', 'Cơ chế'],
    ['SPEC (chưng cất)', '18', 'bộ chưng cất bịa giá trị category_leaf không tồn tại (15/18) → FilterTool/SearchTool tool_error ngay bước 1, dây chuyền bad_reference'],
    ['PLAN', '27', '22 ca ask_user làm rõ — tất cả có spec.uncategorized_ok = true, tức planner phớt lờ tín hiệu dự phòng của chính spec; 3 ca RankTool sai tham số'],
    ['RETRIEVE', '6', 'timeout SQL do truy vấn fallback quá rộng; tất cả có danh mục spec chưa xác minh'],
    ['FILTER/RANK, ANSWER', '0', 'không bao giờ đến được'],
], ncols=3))
app.append(tbl_caption('Bảng B.7. Phân bố 51 ca thất bại descriptive theo tầng'))
app.append(B('90% thất bại (46/51) truy về tầng đặc tả — cụ thể bộ chưng cất sinh danh mục catalog không '
             'tồn tại; không ca nào chết ở xếp hạng hay soạn câu trả lời. Điều này làm sắc claim nút '
             'thắt: không phải chất lượng truy xuất mà là hiệu lực của đặc tả — hệ thống hỏi catalog những '
             'danh mục nó không có, rồi hoặc lỗi hoặc hỏi người dùng không cần thiết. Hai phát hiện phụ: '
             '(i) SearchTool (đường semantic) thất bại cả 6 lượt gọi trong các quỹ đạo này — đường SQL của '
             'FilterTool là kênh truy xuất duy nhất hoạt động; (ii) RankTool thất bại cả 5 lượt do sai tham '
             'số (user_id rỗng/unknown).'))
app.append(B('Cách giải quyết — spec_category_repair + reflection: hai sửa đo được đánh đúng các tầng '
             'trên: (1) spec_category_repair — giết các danh mục ảo ở tầng SPEC: category_unverified '
             '107 → 2, task_success descriptive 0,480 → 0,587; (2) reflect_rounds = 1 — planner lập lại kế '
             'hoạch sau bước lỗi kèm báo cáo lỗi: task_success descriptive 0,837 so với 0,587 (+25 điểm %), '
             'kích hoạt trên 64/196 request descriptive; phân tích discordant cho thấy các ca lỗi dây chuyền '
             '→ danh sách rỗng chuyển thành thành công sạch. Đáng chú ý agent.yaml vốn đã mặc định '
             'reflect_rounds = 1 — mọi arm đánh giá trước đây đều tắt nó một cách tường minh, nên các số '
             'liệu lịch sử đánh giá thấp cấu hình triển khai. Stack mặc định hiện tại ≈ repair ON + '
             'reflect ON. Các ca thất bại descriptive còn lại sau hai sửa không còn ở tầng đặc tả — là '
             'timeout SQL của FilterTool và miss tầng truy xuất còn sót.'))
app.append(heading(3, 'B.4.1. Sự cố chất lượng dữ liệu — không gian chỉ mục cũ trong truy vấn descriptive'))
app.append(B('Phẫu thuật descriptive phát hiện một lỗi pipeline: cả 86 request descriptive có mục tiêu giữ '
             'lại trỏ tới sản phẩm không liên quan (ví dụ “vỏ Joy-Con” → ổ cứng ngoài 8TB; “figure '
             'Skylanders” → chuột Logitech). Nguyên nhân gốc: descriptive_queries.jsonl được dựng ngày '
             '25/11/2026 trên không gian item2id trước v3; lần rebuild corpus v3 (28/11/2026) gán lại giá '
             'trị item_idx — phép join item2id.get(item_id, fallback_idx) âm thầm resolve các chỉ số cũ, '
             'và vì không gian chỉ mục dày nên giá trị cũ vẫn map tới sản phẩm hợp lệ nhưng sai, không báo '
             'lỗi. Khôi phục: tập item dự kiến còn nguyên dưới dạng target_item_ids.json (196 id ổn định '
             'dạng Domain::ASIN, đều có trong item2id v3) và target_query_translations.jsonl (item_id → '
             'en_query, kiểm chứng ngữ nghĩa khớp tiêu đề); các truy vấn VI bị mất (gitignore, chưa commit). '
             'Khắc phục: investigations/retrieval_benchmark/rebuild_descriptive_queries.py tái sinh truy '
             'vấn VI qua LLM và suy lại item_idx từ item2id hiện tại → descriptive_queries.jsonl mới (196 '
             'dòng, kiểm chứng mẫu 6/6); file cũ giữ làm descriptive_queries.STALE_pre_v3.jsonl. Tác động '
             'lên số liệu: mọi chỉ số mục tiêu của descriptive (hit_rate@10, task_success_relevant, số '
             'retrieval oracle) trong các lượt dùng file cũ — kể cả v3_baseline/exp_1 và các arm '
             'descriptive_kind — đo trên mục tiêu bị hỏng; task_success mức quá trình (0,407) không đổi '
             'cách diễn giải nhưng loại này cần chạy lại trên truy vấn đã sửa để có số sạch (đã thực hiện '
             'ở spec_repair/exp_{1,2}: baseline task_success 0,480 trên n = 196). Bài học phương pháp: trôi '
             'không gian chỉ mục âm thầm giữa sinh artifact và rebuild corpus là hazard tái lập thật; '
             'cách sửa là khóa artifact bền bằng id ổn định (Domain::ASIN), không bao giờ bằng chỉ số vị '
             'trí.'))

# ---- B.5 history density ----
app.append(heading(2, 'B.5. Mật độ lịch sử người dùng so với benchmark đã công bố'))
app.append(B('Bảng B.8 so sánh độ dài lịch sử nhân quả tại thời điểm dự đoán giữa corpus của đồ án (17,76 '
             'triệu người dùng, không lọc) và InstructRec-Books (bộ dữ liệu của MemRec):'))
app.append(make_tbl(tbl_template, [
    ['Chỉ số', 'Corpus đồ án', 'InstructRec-Books (MemRec)'],
    ['Median lịch sử', '1', '~27'],
    ['Trung bình', '2,5', '28,2'],
    ['p90', '5', '—'],
    ['≥10 tương tác', '3,4% người dùng', 'đa số người dùng'],
], ncols=3))
app.append(tbl_caption('Bảng B.8. Mật độ lịch sử nhân quả'))
app.append(B('Ngay cả dưới chính bộ lọc ≥5 hành động của InstructRec, đuôi dày của đồ án (2,07 triệu người '
             'dùng, trung bình 9,5) vẫn mỏng hơn khoảng 3 lần mức trung bình của họ. Khác biệt cấu trúc: '
             'lọc quần thể (họ loại người dùng/item <5 hành động), chỉ tương tác mua được xác minh ở phía đồ '
             'án, miền mua không thường xuyên so với miền nhiều review, N = 10 so với pool-100 ứng viên, '
             'và chia loại theo thời gian leave-one-out so với tách kind theo thời gian. Hàm ý: cơ chế '
             'memory kiểu memrec được đánh giá nơi điều kiện tiên quyết (lịch sử giàu) đúng theo cấu trúc; '
             'các kết quả âm trên user_history_context và profile sở thích không phải lỗi phương pháp — '
             'nền dữ liệu không tồn tại. Điều này dự đoán trước sổ thực nghiệm: mọi arm memory/profile '
             'đều thua; mọi arm tầng đặc tả đều thắng.'))
app.append(B('Thí nghiệm rerank lát dày (B.3) là đối chứng xác nhận diễn giải này: cho phương pháp đúng '
             'điều kiện tiên quyết thì hiệu năng gần tăng gấp đôi — dù baseline CF hưởng lợi ngang, vẫn '
             'còn khoảng cách phương pháp dư.'))

# ---- B.6 literature-comparable pooled eval ----
app.append(heading(2, 'B.6. Đánh giá tương đương tài liệu trên pool ứng viên'))
app.append(B('Các bài báo gần như luôn báo cáo top-k trên pool ứng viên (10–100), không bao giờ toàn '
             'catalog. Các protocol của đồ án bắt chước điều này nhưng thêm tính trung thực:'))
app.append(make_tbl(tbl_template, [
    ['Protocol', 'Cách dựng pool', 'Oracle?'],
    ['full_catalog', 'mọi sản phẩm hiển thị', '— (neo trung thực)'],
    ['category_history_coarse', 'danh mục chính trong lịch sử người dùng', 'không'],
    ['category_query_implied', 'danh mục suy ra từ yêu cầu/quỹ đạo ∪ lịch sử', 'không (mặc định)'],
    ['category_coarse / category_fine_min100', 'danh mục của chính mục tiêu', 'có — chỉ chẩn đoán'],
    ['sampled pools', '1 mục tiêu + âm tính uniform/catneg/popneg, seed 0–1', 'không'],
], ncols=3))
app.append(tbl_caption('Bảng B.9. Các protocol đánh giá'))
app.append(B('Độ phủ trên 196 mục tiêu: history_coarse 28,1%, query_implied 28,6% in-pool — luôn báo kèm '
             'targets_in_pool để chỉ số pool không bị đọc như khẳng định toàn catalog.'))
app.append(make_tbl(tbl_template, [
    ['Hệ thống', 'Dữ liệu/miền', 'Catalog', 'Mật độ lịch sử', 'Protocol', 'Headline', 'So với baseline train'],
    ['RecMind', 'Amazon Beauty', '~22k', 'dày (lọc ≥5)', 'pool 100', 'HR@10 0,156, NDCG@10 0,106', 'THUA P5 0,216'],
    ['ItemRAG/MemRec/AgentCF++', 'Amazon Books/Games/Movies/Yelp', 'lát nhỏ', 'trung bình ~28 mục lịch sử', 'pool 10', 'HR/NDCG@k tầm trung', 'hỗn hợp so với SASRec...'],
    ['InteRecAgent', 'Amazon Beauty/Games, Steam, Reddit', 'nhỏ', 'n/a (theo phiên)', 'retrieval R@5 toàn catalog + rank pool-20', '—', 'thắng baseline MF ở tác vụ retrieval'],
    ['Đồ án — llm_rerank', 'Amazon đa miền (Video_Games, Toys_and_Games, Electronics)', '2,64 triệu', 'median 1 mục lịch sử', 'pool 10–100', 'HR@10 0,306 (pool100)', 'THUA itemknn/popularity'],
    ['Đồ án — agent (task_success)', 'cùng trên', 'cùng trên', 'cùng trên', 'toàn catalog', '0,85–1,00 trên 5/7 loại (0,837 descriptive trên stack hiện tại)', 'n/a — chỉ số hành vi'],
], ncols=7))
app.append(tbl_caption('Bảng B.10. So sánh với các agent đã công bố'))
app.append(B('Caveat lệch miền (quan trọng cho luận văn): mọi con số agent đã công bố đến từ catalog '
             'một miền nhiều review (Beauty/Books/Games/MovieTV/Yelp) nơi người dùng tích lũy hàng chục '
             'tương tác — điều kiện tiên quyết mà các phương pháp memory/profile cần. Corpus của đồ án là '
             'catalog đa miền mua không thường xuyên (TV, console, đồ chơi) nơi median lịch sử = 1 theo bản '
             'chất miền. Hai hệ quả: (1) kết quả memory dương của họ không tái lập được ở đây theo cấu '
             'trúc — không phải lỗi phương pháp mà là điều kiện tiên quyết vắng mặt; (2) ngược lại '
             'protocol toàn catalog, chia thời gian, chỉ mua được xác minh, gồm cả cold-start của đồ án '
             'chặt hơn bất kỳ bài đã công bố — tính tương đương chạy hai chiều và đồ án nói rõ thay vì '
             'chọn chiều có lợi. InteRecAgent minh họa cực đối lập: không protocol thời gian nào (snapshot '
             'tĩnh, SQL trên giá/visited_num không che) nên xử lý ràng buộc đo được với họ nhưng là dead '
             'code với đồ án cho đến khi có price_visible (B.1 dòng 21).'))
app.append(B('Kết luận: trên protocol pool chung, thành phần LLM của đồ án hành xử như mọi agent LLM đã '
             'công bố — dưới sàn CF. Không bài nào báo cáo next-item toàn catalog trên catalog 2,6 triệu; '
             'số toàn catalog của đồ án không tương đương theo cấu trúc, đó là lý do báo cáo cả hai '
             'protocol. Ma trận miền đầy đủ từng bài ở B.2.4.'))

# ---- B.7 infra caveats ----
app.append(heading(2, 'B.7. Caveat hạ tầng và giới hạn còn lại'))
app.append(B('Các caveat hạ tầng và lịch sử chiến dịch sau ảnh hưởng đến cách đọc số liệu:'))
app.append(B('(1) Lần chạy user_history đầu tiên (exp_4) chết khoảng 95% — tiến trình chết âm thầm, '
             'stderr rỗng, không giải thích được; lần chạy lại trên v3 thay thế nó (ghi nhận như caveat '
             'kỹ thuật, không phải kết quả). (2) Fragility hạ tầng quan sát 2026-02: MemoryError cuối '
             'lượt chạy trong mapping_hash(user2id) (sort 17,76 triệu người dùng) khi ≥2 tiến trình đánh '
             'giá giữ corpus đồng thời — trajectory và summary vẫn còn; và crash cứng 0xC0000005 khi ba '
             'corpus nạp đồng thời. (3) Các ô campaign_001 (planner_memory / LLM composer / multi_turn) '
             'đo ngày 10/11/2026 trên stack trước v3/trước distill_spec — verdict ghi nhận ở mức định '
             'hướng, không phải headline. (4) price_visible được gắn nhãn phi nhân quả — trôi giá snapshot '
             'trong cửa sổ val+test là xấp xỉ được chấp nhận; rating_number/average_rating vẫn bị che sau '
             'proxy fit-split; loại constrained chỉ tồn tại dưới chính sách này — arm nhân quả không sinh '
             'được nó theo thiết kế. (5) Phát hiện reflect_rounds: agent.yaml mặc định bật trong khi mọi '
             'overlay đánh giá đều tắt — toàn bộ số liệu trước 2026-02 đo một cấu hình suy giảm; task_'
             'success descriptive hiện tại là 0,837 chứ không phải 0,48–0,59 như các dòng trước gợi ý. '
             '(6) Mục mở: nhánh cleanup/unused-agent-arms chưa quyết; chiến dịch headline cuối trên cấu '
             'hình triển khai là tùy chọn, chưa chạy — các số hiện tại là kết quả A/B từng arm, vốn là '
             'dạng bằng chứng mạnh hơn. Mỗi thư mục chạy chứa config.yaml + metrics.json + report.md; '
             'manifest chuỗi-kiểm chứng trước mỗi lượt đánh giá.'))

xml = xml[:last_sect.start()] + '\n'.join(app) + '\n' + xml[last_sect.start():]

open(docpath, 'w', encoding='utf-8').write(xml)
print('done — main text + appendix B')

