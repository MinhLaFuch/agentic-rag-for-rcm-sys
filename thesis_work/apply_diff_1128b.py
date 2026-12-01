# -*- coding: utf-8 -*-
"""Second pass: sync thesis with REPO_GUIDE/EVALUATION_REPORT verdicts (2026-11-28)."""
import zipfile, re, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')

SRC = '52300145_52300150_v4.docx'
WORK = 'v4e_unpacked'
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
for m in blocks():
    b = m.group(0)
    if not b.startswith('<w:p'):
        continue
    t = ptext(b).strip()
    st = pstyle(b)
    if st == 'Nidungvnbn' and 'body' not in _t and len(t) > 80:
        _t['body'] = b
assert 'body' in _t

def find_block(substr):
    for m in blocks():
        b = m.group(0)
        if b.startswith('<w:p') and substr in ptext(b):
            return m
    return None

def insert_after(substr, newparas):
    global xml
    m = find_block(substr)
    assert m, f'anchor not found: {substr[:60]}'
    xml = xml[:m.end()] + '\n' + '\n'.join(newparas) + xml[m.end():]

def replace_para(substr, newtext):
    global xml
    m = find_block(substr)
    assert m, f'anchor not found: {substr[:60]}'
    xml = xml[:m.start()] + make_para(m.group(0), newtext) + xml[m.end():]

B = lambda s: make_para(_t['body'], s)

# ---- 1. Ch3 distill para: flag now ON by default ----
replace_para('Khi cờ distill_spec được bật, trước khi lập kế hoạch',
    'Trước khi lập kế hoạch, khi cờ agent_eval.distill_spec bật (mặc định bật trong cấu hình tốt nhất), hệ thống '
    'thực hiện một bước chưng cất đặc tả: một mô hình ngôn ngữ lớn chuyển yêu cầu ngôn ngữ tự nhiên thành đặc tả có '
    'cấu trúc (loại yêu cầu, danh mục thô và lá, giá tối đa, điểm đánh giá tối thiểu, danh sách loại trừ, sản phẩm '
    'tham chiếu và các thuộc tính suy ra). Đặc tả được kiểm tra theo lược đồ cố định, chuẩn hóa nhãn danh mục theo '
    'kho sản phẩm, rồi chèn vào prompt của planner như nguồn ràng buộc ưu tiên; đồng thời nó là đối tượng của các '
    'chỉ số spec_* trong đánh giá. Bước này tốn thêm một lượt gọi mô hình nhỏ cho mỗi yêu cầu. Cờ '
    'availability_dates bổ sung mốc thời gian khả dụng của sản phẩm để lọc những mặt hàng phát hành sau mốc dữ liệu, '
    'ngăn gợi ý sản phẩm chưa tồn tại tại thời điểm đánh giá.')

# ---- 2. Ch3 catalog v3 para: correct FTS claim ----
replace_para('Phiên bản lược đồ kho hiện tại (bản 3) bổ sung ba trường văn bản',
    'Phiên bản lược đồ kho hiện tại (bản 3) bổ sung ba trường cho bảng sản phẩm: brand (thương hiệu), release_date '
    '(ngày phát hành, phục vụ kiểm tra khả dụng theo thời gian) và features (đặc điểm sản phẩm); chỉ mục toàn văn '
    'FTS5 được mở rộng thêm brand trong khi features cố ý không đưa vào FTS vì thăm dò cho thấy làm giảm recall '
    '(0,639 → 0,529 ở recall@200). Bước làm sạch còn có cờ only_verified_purchase để chỉ giữ các lượt mua được xác '
    'minh. Ba trường mới phục vụ bộ lọc mềm, mô hình xếp hạng lại và các truy vấn giàu thuộc tính.')

# ---- 3. Ch3 rerank para: negative verdict ----
replace_para('Sau khi các bước công cụ trả về tập ứng viên, một giai đoạn tùy chọn',
    'Sau khi các bước công cụ trả về tập ứng viên, một giai đoạn tùy chọn (cờ agent.rerank_stage, mặc định tắt; '
    'áp dụng cho các loại yêu cầu descriptive, personalized và similar với trần 50 ứng viên) cho phép LLM chấm lại '
    'từng ứng viên theo lược đồ nghiêm ngặt {item_id, score, rationale} với thang điểm 0–1. Mỗi ứng viên được trình '
    'bày bằng tiêu đề, thương hiệu, đặc điểm (cắt còn khoảng 200 ký tự) và điểm prior của mô hình; đầu ra được kiểm '
    'chứng JSON theo chuỗi dự phòng (json_schema nghiêm ngặt → json_object → parse từ prompt), và khi mọi cách đều '
    'thất bại hệ thống quay về thứ tự do công cụ trả về thay vì bịa điểm số. Đây là biến thể type-2-single: LLM '
    'đảm nhiệm phán đoán “sản phẩm nào phù hợp nhất” ở bước cuối, trong khi tập ứng viên vẫn do truy xuất chuyên '
    'biệt sinh ra — khác với hướng generate-then-ground (LLM tự nêu tên sản phẩm rồi mới ánh xạ về ID danh mục). '
    'Đánh giá cho kết quả âm trên cả hai protocol: trên 1.160 sampled pool (pool 10–100, âm tính uniform/catneg), '
    'llm_rerank thua itemknn và popularity về HR@1 lẫn HR@10; trên 86 request descriptive thật (cùng tập với '
    'baseline), task_success 0,349 → 0,372 với 20 thắng/18 thua — không có ý nghĩa thống kê (p≈0,87), hit_rate@10 '
    'giảm từ 3 xuống 0 và chi phí tăng khoảng 0,025 USD/request. Cờ agent.rerank_stage.enabled giữ TẮT và được báo '
    'cáo như một kết quả âm.')

# ---- 4. Ch3 user_history para: negative verdict ----
replace_para('Một biến thể cá nhân hóa khác là cờ agent_eval.user_history_context',
    'Một biến thể cá nhân hóa khác là cờ agent_eval.user_history_context: khi bật, hệ thống chèn tối đa N sản phẩm '
    'người dùng mua gần nhất (mặc định 10, lấy từ phần fit của tập chia nên đảm bảo nhân quả) vào prompt planner dưới '
    'dạng “tiêu đề (danh mục) [item_id]”, kèm chỉ dẫn chỉ dùng để cá nhân hóa và không gợi ý lại sản phẩm đã mua. Cờ '
    'chỉ áp dụng cho hai loại yêu cầu personalized và similar — tiêm cho mọi loại làm descriptive tụt khoảng 0,13 '
    'nên phải giới hạn theo loại. Đánh giá cuối (Thí nghiệm N) cho kết quả âm: hit/recall@10 của personalized giảm '
    'từ 0,013 xuống 0,000 và không có lượt thắng nào trên mọi loại — phù hợp với phát hiện planner không nhìn thấy '
    'nội dung item — nên cờ giữ TẮT.')

# ---- 5. Ch5 (N) user_history: negative verdict ----
replace_para('user_history_context (N): cờ inject tối đa 10 sản phẩm',
    'user_history_context (N): cờ inject tối đa 10 sản phẩm mua gần nhất (thuộc fit split, đảm bảo nhân quả) vào '
    'prompt planner — ban đầu áp cho mọi loại làm descriptive tụt khoảng 0,13 nên được giới hạn chỉ còn '
    'personalized/similar. Kết quả âm (exp_5 so với cấu hình tốt nhất): personalized hit/recall@10 giảm 0,013 → '
    '0,000, answer_ok giảm 1 và không có lượt thắng nào trên mọi loại; cơ chế phù hợp với phát hiện “planner '
    'không nhìn thấy nội dung item” — cờ giữ TẮT, báo cáo như kết quả âm đã đóng.')

# ---- 6. Ch5 new para (R) LLM rerank negative, after (O) vi_translate para ----
insert_after('cầu nối từ điển vi_bridge_hybrid vẫn là thành phần tạo khác biệt chính', [B(
    'LLM rerank stage (R): giai đoạn chấm lại ứng viên bằng LLM (mục 3.5.8) cho kết quả âm trên cả hai protocol — '
    'trên 1.160 sampled pool thua itemknn/popularity về HR@1 và HR@10 (pool100_uniform HR@10: 0,306 so với 0,409 '
    'và 0,388); trên 86 request descriptive thật task_success 0,349 → 0,372 (20 thắng/18 thua, p≈0,87), '
    'hit_rate@10 giảm 3 → 0, chi phí thêm khoảng 0,025 USD/request — cờ giữ TẮT.')])

# ---- 7. Ch5 descriptive limitation: v3 number ----
replace_para('Loại descriptive đạt task_success 0,403 — thấp hơn các loại chuẩn',
    'Loại descriptive đạt task_success khoảng 0,40 (0,407 trên cấu hình tốt nhất với corpus v3) — thấp hơn các loại '
    'chuẩn; scorer học và lọc danh mục áp đại trà chưa vượt baseline.')

# ---- 8. Ch5 (K) mention v3 baseline number ----
replace_para('descriptive kind (K): loại yêu cầu mô tả do LLM viết ban đầu thất bại nặng',
    'descriptive kind (K): loại yêu cầu mô tả do LLM viết ban đầu thất bại nặng (task_success 0,01, tool_error '
    '0,709); qua các vòng sửa prompt liên tiếp (exp_1 đến exp_5) đạt 0,403 ở cấu hình tốt nhất (0,407 trên corpus '
    'v3) — cold_text 1,0, unanswerable 1,0, exclusion 0,975, similar 0,95, ambiguous 1,0 — loại này vẫn là điểm '
    'yếu đã biết, trong khi các loại chuẩn không bị ảnh hưởng.')

open(docpath, 'w', encoding='utf-8').write(xml)
if os.path.exists(SRC):
    os.remove(SRC)
with zipfile.ZipFile(SRC, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, dirs, files in os.walk(WORK):
        for f in files:
            fp = os.path.join(root, f)
            z.write(fp, os.path.relpath(fp, WORK).replace(os.sep, '/'))
print('done')
