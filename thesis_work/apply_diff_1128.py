# -*- coding: utf-8 -*-
"""Apply THESIS_DIFF.md (2026-11-28) to thesis_work/52300145_52300150_v4.docx."""
import zipfile, re, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')

SRC = '52300145_52300150_v4.docx'
WORK = 'v4d_unpacked'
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

# ---------- templates ----------
_t = {}
for m in blocks():
    b = m.group(0)
    if not b.startswith('<w:p'):
        continue
    t = ptext(b).strip()
    st = pstyle(b)
    if st == 'Nidungvnbn' and 'body' not in _t and len(t) > 80:
        _t['body'] = b
    if st == 'Heading3' and t == 'RankTool' and 'h3' not in _t:
        _t['h3'] = b
    if st == 'Heading2' and t.startswith('A.3.') and 'h2app' not in _t:
        _t['h2app'] = b
    if st == 'Nidungvnbn' and t.startswith('Bruch, S.') and 'ref' not in _t:
        _t['ref'] = b
assert all(k in _t for k in ('body', 'h3', 'h2app', 'ref')), _t.keys()

def find_block(substr, style=None, exact=False):
    for m in blocks():
        b = m.group(0)
        if not b.startswith('<w:p'):
            continue
        t = ptext(b)
        if style and pstyle(b) != style:
            continue
        if (t.strip() == substr) if exact else (substr in t):
            return m
    return None

def insert_after(substr, newparas, style=None, exact=False):
    global xml
    m = find_block(substr, style=style, exact=exact)
    assert m, f'anchor not found: {substr[:60]}'
    xml = xml[:m.end()] + '\n' + '\n'.join(newparas) + xml[m.end():]

def insert_before(substr, newparas, style=None, exact=False):
    global xml
    m = find_block(substr, style=style, exact=exact)
    assert m, f'anchor not found: {substr[:60]}'
    xml = xml[:m.start()] + '\n'.join(newparas) + '\n' + xml[m.start():]

def replace_para(substr, newtext, style=None, exact=False):
    global xml
    m = find_block(substr, style=style, exact=exact)
    assert m, f'anchor not found: {substr[:60]}'
    xml = xml[:m.start()] + make_para(m.group(0), newtext) + xml[m.end():]

B = lambda s: make_para(_t['body'], s)
H3 = lambda s: make_para(_t['h3'], s)
H2A = lambda s: make_para(_t['h2app'], s)
R = lambda s: make_para(_t['ref'], s)

# ================= E1. Ch2 related work =================
insert_after('Đề tài không đi theo hướng Agent-as-User-Simulator', [B(
    'Về các hệ thống agentic gần đây: InteRecAgent (Huang và cộng sự, 2025) tổ chức quy trình '
    'plan-first với CandidateBuffer và mô hình xếp hạng UniRec nhưng không dùng LLM để chấm lại ứng viên; '
    'Tool-Rec (Zhao và cộng sự, 2024) để LLM đóng vai người dùng thay thế, gọi các tool xếp hạng và truy xuất '
    'trên top-K của mô hình truyền thống; MemRec (Chen và cộng sự, 2026) chấm từng ứng viên bằng LLM theo lược đồ '
    '{item_id, score, rationale} với bộ nhớ cộng tác nhiều giai đoạn; BiLLP (Shi và cộng sự, 2024) và T-PRA '
    '(Wang và cộng sự, 2025) theo hướng generate-then-ground — LLM sinh đề xuất rồi mới ánh xạ về định danh danh mục. '
    'Khảo sát DACNTT 2627 phân loại các hệ thống này thành Type 1 (ranker truyền thống), Type 2 single (một LLM agent '
    'đảm nhiệm phán đoán gợi ý), Type 2 multi và Type 3; hệ thống của đề tài tương ứng Type 2 single — truy xuất '
    'chuyên biệt sinh tập ứng viên trên danh mục lớn, còn LLM lập kế hoạch và (tùy chọn) chấm lại ứng viên cuối. '
    'Điểm khác biệt còn lại so với các hệ thống trên là đánh giá trên danh mục thương mại điện tử thực quy mô hàng '
    'triệu sản phẩm với giao thức năm tầng.')])

# ================= E2. Ch3 catalog schema v3 =================
insert_after('Kho được khóa ở chế độ chỉ đọc bằng hai lớp', [B(
    'Phiên bản lược đồ kho hiện tại (bản 3) bổ sung ba trường văn bản cho bảng sản phẩm và chỉ mục toàn văn: brand '
    '(thương hiệu), release_date (ngày phát hành, phục vụ kiểm tra khả dụng theo thời gian) và features (đặc điểm '
    'sản phẩm); bước làm sạch còn có cờ only_verified_purchase để loại các lượt mua không được xác minh. Việc mở '
    'rộng trường văn bản tạo điều kiện cho truy xuất ngữ nghĩa và cho giai đoạn xếp hạng lại bằng LLM sử dụng '
    'thuộc tính sản phẩm mà trước đây planner không nhìn thấy.')])

# ================= E3. Ch3 "Sáu công cụ" -> "Sáu công cụ chính" =================
replace_para('Sáu công cụ được chia thành bốn nhóm',
    'Sáu công cụ chính được chia thành bốn nhóm theo chức năng (Bảng 3.3); SoftFilterTool là công cụ tùy chọn bổ sung, '
    'chỉ được thêm vào bộ công cụ khi cờ cấu hình tương ứng bật (mục SoftFilterTool bên dưới). Các giới hạn thời gian chạy dùng chung '
    '(tối đa 1000 ứng viên, 100 dòng cho mỗi truy vấn metadata, 5 giây cho truy vấn SQL) được đặt trong cấu hình. '
    'Planner mặc định được cấp năm công cụ (không gồm MemoryTool); cấu hình planner có memory cấp thêm MemoryTool, '
    'thành sáu công cụ.')

# ================= E4. Ch3 SoftFilterTool + relax_on_empty =================
insert_after('Dưới chính sách metadata mặc định (mục 3.2.3), giá và điểm đánh giá bị che', [
    B('Khi cờ agent.soft_filter.relax_on_empty bật, FilterTool tự bỏ một ràng buộc ưu tiên thấp nhất rồi chạy lại '
      'một lần nếu truy vấn trả về 0 dòng — cơ chế an toàn cho trường hợp bộ lọc quá chặt làm rỗng tập ứng viên.'),
    H3('SoftFilterTool'),
    B('Chức năng. SoftFilterTool là biến thể truy xuất mềm lấy cảm hứng từ phân loại ràng buộc cứng/mềm: ràng buộc '
      'cứng (miền, danh mục chính xác, giới hạn giá/đánh giá được nêu như yêu cầu, cửa hàng, và mọi yêu cầu loại trừ) '
      'vẫn do FilterTool xử lý bằng SQL; ràng buộc mềm (tương tự theo sản phẩm hạt giống, từ ngữ chỉ không khí/dịp, '
      'danh sách thuộc tính mô tả mang tính mong muốn) được SoftFilterTool chấm điểm trên thang [0,1] cho từng ứng '
      'viên thay vì loại hẳn — công cụ không bao giờ trả về tập rỗng mà degrade về các ứng viên đầu bảng. Động lực '
      'thiết kế: phân tích funnel cho thấy khoảng 72,5% yêu cầu dừng ở tầng truy xuất vì không có ứng viên nào chứa '
      'mục tiêu, nên một cơ chế “không rỗng” là lưới an toàn cần thiết.'),
    B('Cách thực hiện và vị trí. Công cụ nhận seed items hoặc pool ứng viên từ bước trước (tham chiếu '
      '$N.candidates hoặc $union.candidates), kết hợp bộ lọc metadata và từ khóa truy vấn; điểm mềm chỉ làm giảm điểm '
      'chứ không loại trừ — trừ các khóa exclude_* vẫn giữ tính cứng. Đầu ra candidates đi vào RankTool như mọi '
      'nguồn khác. Cờ agent.soft_filter.enabled mặc định TẮT; khi bật, prompt planner được chèn thêm khối hướng dẫn '
      'phân biệt ràng buộc cứng/mềm (soft_filter_block), tương tự cơ chế của distilled_spec_block.'),
])

# ================= E5. Ch3 LLM rerank stage =================
insert_before('Memory và cá nhân hóa', [
    H3('Giai đoạn xếp hạng lại bằng LLM'),
    B('Sau khi các bước công cụ trả về tập ứng viên, một giai đoạn tùy chọn (cờ agent.rerank_stage, mặc định tắt; '
      'áp dụng cho các loại yêu cầu descriptive, personalized và similar với trần 50 ứng viên) cho phép LLM chấm lại '
      'từng ứng viên theo lược đồ nghiêm ngặt {item_id, score, rationale} với thang điểm 0–1. Mỗi ứng viên được trình '
      'bày bằng tiêu đề, thương hiệu, đặc điểm (cắt còn khoảng 200 ký tự) và điểm prior của mô hình; đầu ra được kiểm '
      'chứng JSON theo chuỗi dự phòng (json_schema nghiêm ngặt → json_object → parse từ prompt), và khi mọi cách đều '
      'thất bại hệ thống quay về thứ tự do công cụ trả về thay vì bịa điểm số. Đây là biến thể type-2-single: LLM '
      'đảm nhiệm phán đoán “sản phẩm nào phù hợp nhất” ở bước cuối, trong khi tập ứng viên vẫn do truy xuất chuyên '
      'biệt sinh ra — khác với hướng generate-then-ground (LLM tự nêu tên sản phẩm rồi mới ánh xạ về ID danh mục). '
      'Đánh giá riêng của giai đoạn này mới ở mức thử nghiệm ban đầu (rerank_pool_eval trên tập ứng viên cố định).'),
], style='Heading3', exact=True)

# ================= E6. Ch3 user_history_context =================
insert_after('không thay thế được thông tin mà người dùng nêu trực tiếp trong yêu cầu', [B(
    'Một biến thể cá nhân hóa khác là cờ agent_eval.user_history_context: khi bật, hệ thống chèn tối đa N sản phẩm '
    'người dùng mua gần nhất (mặc định 10, lấy từ phần fit của tập chia nên đảm bảo nhân quả) vào prompt planner dưới '
    'dạng “tiêu đề (danh mục) [item_id]”, kèm chỉ dẫn chỉ dùng để cá nhân hóa và không gợi ý lại sản phẩm đã mua. Cờ '
    'chỉ áp dụng cho hai loại yêu cầu personalized và similar — thực nghiệm cho thấy tiêm cho mọi loại làm loại '
    'descriptive tụt khoảng 0,13 nên phải giới hạn theo loại (Thí nghiệm N, chương 5).')])

# ================= E7. Ch3 demo images =================
insert_after('Demo: giao diện demo giữ một Session cho mỗi người dùng', [B(
    'Giao diện demo còn hiển thị ảnh sản phẩm: URL ảnh được lưu trong bảng phụ item_images.parquet (khoảng 2,64 triệu '
    'sản phẩm, độ phủ gần như toàn bộ danh mục) và hiển thị dạng thư viện ảnh trong tab kết quả, không yêu cầu xây '
    'dựng lại kho.')])

# ================= E8. Ch3 toolkit count note =================
replace_para('Danh sách công cụ mà mỗi tác tử được dùng được khai báo tập trung',
    'Danh sách công cụ mà mỗi tác tử được dùng được khai báo tập trung tại một nơi. Planner mặc định có năm công cụ: '
    'SearchTool, SimilarTool, RankTool, LookupTool và FilterTool. Cấu hình planner có memory bổ sung MemoryTool, thành '
    'sáu công cụ; SoftFilterTool chỉ được thêm khi cờ agent.soft_filter bật. Việc khai báo tập trung bảo đảm rằng khi '
    'so sánh hai cấu hình, chênh lệch về công cụ là có chủ đích và đo được, và mô tả công cụ trong prompt luôn khớp '
    'với công cụ thực sự khả dụng.')

# ================= E9. Ch4 protocol suite =================
insert_after('cho phép so sánh công bằng hơn đánh giá đầu–cuối', [B(
    'Bên cạnh các track trên, chương thực nghiệm còn đánh giá mô hình và tác tử theo bộ protocol lấy mẫu (sampled-pool) '
    'theo chuẩn mực của các hệ thống agentic gợi ý trong tài liệu: pool kích thước 10/20/100 với ba cách lấy negative '
    '(uniform, negative phổ biến — popneg, và negative cùng danh mục — catneg), chấm song song các ranker offline '
    '(popularity, same_category, itemknn) và quỹ đạo agent_planner trên cùng các lần rút pool; kèm các protocol cứng '
    '(toàn catalog, loại trừ lịch sử người dùng) và mềm (pool deterministic theo danh mục thô/mịn/lịch sử).')])

# ================= E10. Ch5 descriptive update + N/O =================
replace_para('descriptive kind (K): loại yêu cầu mô tả do LLM viết ban đầu thất bại nặng',
    'descriptive kind (K): loại yêu cầu mô tả do LLM viết ban đầu thất bại nặng (task_success 0,01, tool_error 0,709); '
    'qua các vòng sửa prompt liên tiếp (exp_1 đến exp_5) đạt 0,403 ở cấu hình tốt nhất — cold_text 1,0, unanswerable '
    '1,0, exclusion 0,975, similar 0,95, ambiguous 1,0 — loại này vẫn là điểm yếu đã biết, trong khi các loại chuẩn '
    'không bị ảnh hưởng.')
insert_after('loại này vẫn là điểm yếu đã biết', [
    B('user_history_context (N): cờ inject tối đa 10 sản phẩm mua gần nhất (thuộc fit split, đảm bảo nhân quả) vào '
      'prompt planner — ban đầu áp cho mọi loại làm descriptive tụt khoảng 0,13 nên được giới hạn chỉ còn '
      'personalized/similar. Kết quả exp_4: behavioral metrics của personalized/similar/exclusion đạt 0,95+, nhưng '
      'hit_rate@10 xấp xỉ 0 ở mọi loại và descriptive giảm còn 0,347 — tính năng được chứng minh không gây hại nhưng '
      'giá trị cá nhân hóa chưa được chứng minh, giữ mặc định TẮT.'),
    B('vi_translate_mode=llm (O): bộ dịch tiếng Việt dùng LLM (AdaptiveViTranslator) thay cho từ điển cụm từ cố định '
      'cho truy vấn cold — kết quả trung lập trên fast-tier (descriptive 0,357 so với 0,403 của baseline, p≈0,17) vì '
      'SearchTool không tham gia ở các request này; cầu nối từ điển vi_bridge_hybrid vẫn là thành phần tạo khác biệt '
      'chính.'),
])

# ================= E11. Ch5 protocol results (after benchmark para) =================
insert_after('planner 26 case, executor 18, grounding 35, integration 12', [
    B('Đánh giá theo protocol lấy mẫu (P): để so sánh với các hệ thống agentic trong tài liệu, bộ protocol '
      'sampled-pool (pool 10/20/100 × negative uniform/popneg/catneg) chấm trên cùng pool draws với các baseline. '
      'Kết quả exp_004 (116 request, 196 mục tiêu, 5 seed): popularity đạt HR@1 = 0,685 trên pool10_uniform — ngang '
      'itemknn (NDCG@10 0,806 so với 0,812) và vượt trên một số pool — cho thấy protocol lấy mẫu chủ yếu đo độ phổ '
      'biến chứ không đo chất lượng gợi ý; pool100_popneg là spec phân biệt (popularity HR@1 = 0,005). Quỹ đạo '
      'agent_planner không có mục tiêu nào trong pool ở mọi protocol (điểm 0), phù hợp với nút thắt tầng truy xuất '
      'đã phân tích.'),
    B('Candidate recall theo protocol mềm (Q): đo union recall@200 trên các pool danh mục — hard 0,042; '
      'category_coarse 0,058; category_fine_min100 0,059; category_history_coarse 0,046; oracle pool chứa 0,59–0,79 '
      'mục tiêu nhưng history_coarse chỉ 0,17–0,22 — tức ngay cả khi cho phép pool theo danh mục, phần lớn mục tiêu '
      'vẫn nằm ngoài tầm với của truy xuất.'),
])

# ================= E12. Ch5 limitations =================
replace_para('Loại descriptive đạt task_success 0,388',
    'Loại descriptive đạt task_success 0,403 — thấp hơn các loại chuẩn; scorer học và lọc danh mục áp đại trà chưa vượt baseline.')
insert_after('các khác biệt nhỏ chưa có ý nghĩa thống kê', [B(
    'Các hướng làm giàu đã được điều tra và loại trừ: đưa description/features vào embedding dense và vào chỉ mục FTS5 '
    'đều làm giảm recall (0,639 → 0,529 ở recall@200); văn bản review chứa nhiễu; planner không nhìn thấy nội dung '
    'item nên 95,8% mục tiêu bị miss không hề xuất hiện trong output của bất kỳ tool nào — nút thắt nằm ở tầng '
    'truy xuất chứ không phải xếp hạng.')])

# ================= E13. References =================
insert_before('Covington, P., Adams, J.,', [R(
    'Chen, W., Zhao, Y., Huang, J., Ye, Z., Ju, M., Zhao, T., … Zhang, Y. (2026). MemRec: Collaborative '
    'memory-augmented agentic recommender system. Proceedings of the 64th Annual Meeting of the Association for '
    'Computational Linguistics (ACL 2026).')])
insert_after('Understanding the planning of LLM agents: A survey', [R(
    'Huang, X., Lian, J., Lei, Y., Yao, J., Lian, D., … Xie, X. (2025). Recommender AI agent: Integrating large '
    'language models for interactive recommendations. ACM Transactions on Information Systems, 43(4), 96.')])
insert_before('Shinn, N., Cassano, F.,', [R(
    'Shi, W., He, X., Zhang, Y., Gao, C., Li, X., … Feng, F. (2024). Large language models are learnable planners '
    'for long-term recommendation. Proceedings of the 47th International ACM SIGIR Conference on Research and '
    'Development in Information Retrieval.')])
insert_after('A survey on large language model based autonomous agents', [R(
    'Wang, M., Gao, C., Wang, W., Li, Y., … Feng, F. (2025). Tunable LLM-based proactive recommendation agent. '
    'Proceedings of the 63rd Annual Meeting of the Association for Computational Linguistics (ACL 2025).')])
insert_before('Zheng, L., Chiang, W.-L.,', [R(
    'Zhao, Y., Wu, J., Wang, X., Tang, W., Wang, D., … de Rijke, M. (2024). Let me do it for you: Towards LLM '
    'empowered recommendation via tool learning. Proceedings of the 47th International ACM SIGIR Conference on '
    'Research and Development in Information Retrieval.')])

# ================= E14. Appendix A updates =================
# 14a. union.candidates line
replace_para('"$union.candidates" is a special reference',
    '"$union.candidates" is a special reference: the deduplicated merge of `candidates` from EVERY retrieval step '
    '(SearchTool, FilterTool, SimilarTool, SoftFilterTool) that already ran. Prefer it for RankTool when more than '
    'one retrieval step ran, so no retrieved candidate is left out.')
# 14b. distilled_spec_block lines (3 changed lines)
replace_para('How to use it: category_leaf / category_coarse',
    'How to use it: category_leaf -> FilterTool filters.categories_any (most specific label; it is a guess but '
    'FilterTool validates and suggests corrections — use it even when OTHER labels are flagged); category_leaf '
    'listed in category_unverified -> fall back to category_coarse, then domain; category_coarse alone -> '
    'categories_any only if it looks like a catalog label, else domain filter; kind=descriptive -> FilterTool on the '
    'spec\'s category (+ domain if identifiable), never paste the request text into SearchTool.query; '
    'exclusions.item_ids -> filters.exclude_item_ids; exclusions.category_labels -> filters.exclude_categories_any '
    '(never categories_any, and never LookupTool NOT EXISTS); seed_item_id -> SimilarTool items; price_max / '
    'min_rating -> the matching FilterTool filters. kind is advisory only.')
replace_para('The spec is auto-extracted and may be wrong or over-confident:',
    'The spec is auto-extracted and may be wrong or over-confident: if it conflicts with the user\'s words, or the '
    'user asks for something the spec cannot express (e.g. a category that may not exist), trust the user and ask '
    'for clarification when needed — never force retrieval just because a spec is present.')
replace_para('If the spec contains "category_unverified"',
    'If the spec contains "category_unverified", those category names could not be found in the catalog. When the '
    'leaf AND the coarse label are both unverified (or no usable label remains), the request is likely unanswerable '
    '— ask the user to confirm the category instead of running retrieval. A single flagged label with a valid '
    'fallback is not a reason to clarify.')
# 14c. new blocks before A.3 heading
SOFT_LINES = [
    'Hard vs soft constraints:',
    '- HARD constraints are exact, SQL-checkable facts: domain, exact catalog category labels, a price/rating limit '
    'the user states as a requirement, a named store, and every "exclude / not / without" request. Express them with '
    'FilterTool filters — non-matching items are excluded entirely.',
    '- SOFT constraints are preferences, similarity, or taste: "similar to / style of / something like / vibes of", '
    'occasion or mood words ("cozy", "for kids", "premium feel"), descriptive attribute lists that read as wishes '
    'rather than requirements, and any seed items. Express them with SoftFilterTool: pass seeds via `items` (or an '
    'earlier pool via `candidates`, e.g. "$1.candidates" / "$union.candidates") and put preference attributes in '
    '`filters` (same keys as FilterTool) or keywords in `query`. Soft filters only lower a candidate\'s score, never '
    'exclude it — except exclude_* keys, which stay hard. A SoftFilterTool step degrades to top candidates instead '
    'of returning empty.',
    '- Choose SoftFilterTool over FilterTool when the request is descriptive/similarity-based, when the user gives '
    'taste signals rather than exact filters, or after a FilterTool step returned 0 candidates — reuse the same '
    'filters there plus any seed items you have.',
    '- SoftFilterTool `candidates` output feeds RankTool exactly like FilterTool\'s ("$N.candidates" or '
    '"$union.candidates").',
]
HIST_LINES = [
    'User purchase history (most recent first; causal pre-request interactions, personalization context only):',
    '{history_lines}',
    'Use it only to personalize: these items are already purchased, so never recommend them again; the bracketed '
    'item ids are real catalog ids — recent purchases are good SimilarTool seeds, and titles reveal the user\'s '
    'interests for FilterTool/SearchTool choices.',
]
newapp = [
    H2A('A.2.5. Khối hướng dẫn SoftFilterTool (chỉ chèn khi cờ agent.soft_filter bật):'),
    B('Vị trí trong prompt: nối vào cuối system prompt của planner, cùng cơ chế với distilled_spec_block.'),
] + [make_para(_t['body'], s) for s in SOFT_LINES] + [
    H2A('A.2.6. Khối lịch sử mua hàng (chỉ chèn khi cờ user_history_context bật và loại yêu cầu thuộc nhóm '
        'personalized/similar):'),
    B('Vị trí trong prompt: chèn {history_lines} bằng danh sách sản phẩm đã mua gần nhất.'),
] + [make_para(_t['body'], s) for s in HIST_LINES]
insert_before('A.3.', newapp, style='Heading2')

open(docpath, 'w', encoding='utf-8').write(xml)
if os.path.exists(SRC):
    os.remove(SRC)
with zipfile.ZipFile(SRC, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, dirs, files in os.walk(WORK):
        for f in files:
            fp = os.path.join(root, f)
            z.write(fp, os.path.relpath(fp, WORK).replace(os.sep, '/'))
print('done')
