# Bối cảnh thí nghiệm — phần báo cáo chưa nói rõ (chuẩn bị bảo vệ)

Báo cáo (Ch.5 + Phụ lục B) đã mô tả khá đủ *cái gì* và *kết quả*. File này bổ sung *tại sao thiết kế vậy* và *nó chứng minh / không chứng minh điều gì* — phần hội đồng hay hỏi ngược.

## 1. Suite 348 request (Bảng 5.1)

- **Mục đích**: bộ eval đơn lượt chuẩn, cover 7 intent kinds. Request **simulated** từ template trên held-out split — không có query log thật (code tự ghi "no real query log exists offline").
- **Câu hỏi nó trả lời**: "agent có lập kế hoạch + tuân thủ ràng buộc đúng trên từng loại intent không" — KHÔNG trả lời "user thật hỏi gì".
- **Caveat**: 4/7 kind là ORACLE (descriptive/cold_text/exclusion/constrained — constraint suy từ held-out target); descriptive chiếm 196/348 (56%) và query do LLM viết từ metadata của chính item đáp án → thiên về ceiling. Báo cáo đã ghi ở mục giới hạn ("tính chất cận trên của ORACLE") nhưng không nhấn mạnh tỉ trọng 56%.

## 2. Pool_eval — Bảng 5.2 (xếp hạng trên tập ứng viên cùng miền)

- **Mục đích**: tách riêng chất lượng **xếp hạng** khỏi chất lượng **truy xuất**. Agent eval đo end-to-end; pool_eval cho sẵn pool ứng viên cùng miền (domain_matched|pool10) rồi hỏi "ranker chọn đúng target không" — loại bỏ nhiễu từ bước retrieve.
- **Tại sao cần**: nếu pool_eval tốt mà agent eval xấu → bottleneck ở retrieve/planning; ngược lại → ở ranking. Đây là chẩn đoán, không phải benchmark công bố.
- **Caveat**: chỉ chạy trên exp_111 (config triển khai) — claim "agent-invariant" trong campaign config; 3 miền không cân bằng (Toys n=77, VG n=20 "tham khảo", Electronics n=212). `global_random|pool10` là sanity check (ngẫu nhiên phải ~0).

## 3. Paired comparison — Bảng 5.3 Phần A (vs ItemRAG/InteRecAgent)

- **Mục đích**: so công bằng với baseline trên **cùng tập ứng viên cố định** (1 target + 9 âm tính ngẫu nhiên, Toys n=50) — "paired" nghĩa là mọi phương pháp chấm trên cùng pool, loại nhiễu retrieval.
- **Caveat**: pool chỉ 10 item → HR@5 dễ đạt cao (Pop HR@5=0.96); protocol_eval disclosure 0,88–0,96 nghĩa là **không tái lập hoàn toàn** protocol gốc của paper baseline — Phần B (số liệu công bố) chỉ để "định vị bối cảnh", không so trực tiếp. n=50 nhỏ + toys_main n=500 là tập khác.

## 4. Factorial 2×2×2 — Bảng 5.4–5.6 (campaign_009)

- **Mục đích**: định lượng đóng góp từng cơ chế (planner_memory / reflect_rounds / distill_spec) qua contrast đầy đủ — không phải so sánh đơn lẻ.
- **Caveat cốt lõi (nói khéo thành phát hiện)**: multi-turn runner chỉ nhận `reflect_rounds` qua overlay → trên eval đa lượt thực chất chỉ 2 cấu hình hiệu lực; trên suite đơn lượt cả 3 nhân tố đều có tác dụng. Mỗi ô chỉ `run_1`, temperature=0 nhưng provider không tất định → nhiễu ~±0.1 như exp_111 < exp_010.
- **spec_category_repair**: pinned ON nhưng auto-guarded OFF trên ô distill-off — nghĩa là "distill_spec=0" cells không hoàn toàn "không repair"; cần nói rõ repair là guard đi kèm distill.

## 5. Stage-loss — Bảng 5.6 (diagnostics.pool_stage)

- **Mục đích**: truy vết target bị mất ở tầng nào (retrieve → pool → rank → survive) — giải thích nghịch lý task_success cao nhưng Hit@10 ~0.
- **Cách đọc**: "mất ở Retrieve" = target không có trong candidate list ban đầu; agent vẫn trả item hợp lệ khác → task_success cao nhưng không trúng target. Đây là phân tích chẩn đoán trên exp_111.
- **Caveat**: Hit@10/Recall@10 thấp một phần vì task là "tìm đúng 1 ASIN mục tiêu" trên catalog 2.64 triệu — rất khó; metric này đo exact-target chứ không đo chất lượng list.

## 6. Phẫu thuật 51 ca descriptive (mục 5.4.5-ish, trước campaign)

- **Mục đích**: autopsy lỗi trên corpus v3 (n=86) để tìm root cause trước khi chạy campaign — phát hiện SPEC layer (category_leaf bịa) → sinh ra spec_category_repair.
- **Caveat**: n=51 ca fail, corpus v3 **đã cũ** (item_idx space sau đó phải rebuild — chính là sự cố lệch chỉ mục báo cáo tự ghi ở mục sau). Kết quả autopsy dẫn tới can thiệp, không phải eval độc lập.

## 7. Grounding + invented_ids (mục 5.4.x)

- **Mục đích**: đo độ trung thực — câu trả lời có bịa ID/số liệu không.
- **Cách chấm**: rule-based (`check_grounding.py`), `grounded=True` default khi không có gì check; mẫu số grounding = 273/348 (chỉ answer_status_ok). invented_ids = 2/348.
- **Caveat**: đo "câu trả lời bám dữ liệu tool" chứ không đo chất lượng câu trả lời; JEV judge (LLM chấm relevance/clarity/language) có chạy (`jev: true`) nhưng không xuất hiện trong các bảng headline — nếu bị hỏi "sao không dùng judge score" thì đây là chỗ.

## 8. VI translation + Track B (NDCG@10 0.059→0.801)

- **Hai thí nghiệm khác nhau, dễ bị gộp nhầm**:
  - **Track B** (`benchmark_vi_cold_queries.py`): benchmark retrieval 40 query VI curated × 2 biến thể dấu, 5 arms, relevance rule-based → NDCG@10 0.801 cho `vi_bridge_hybrid`. **Raw report.json mất** — chỉ còn số trong bottleneck report.
  - **Demo/runtime**: `vi_translate_mode: "dict"` — phrase-map deterministic trong `vietnamese_query_translator.py`, KHÔNG phải model học. Track B đo arm hybrid (BM25+dense bridge), còn demo mặc định bm25+dict → hai cấu hình khác nhau.
- **Caveat**: relevance label rule-based (domain + must-keywords), dictionary do tác giả viết → một phần circular; query VI curated không phải user thật.

## 9. Multi-turn smoke (13 phiên / 24 lượt)

- **Mục đích** (báo cáo ghi rõ): kiểm tra **ổn định kỹ thuật** của session state ($S.shown_items, $S.constraints), không phải benchmark hiệu năng.
- **Fixture**: viết tay, corpus synthetic `vg_a…vg_j`, **tiếng Anh** — trong khi suite đơn lượt là tiếng Việt template.
- **Caveat**: turn/conversation_success = 1.0 vacuous; item_match/exclusion là mean-of-means không threshold; không persist per-turn breakdown.

## 10. Phụ lục B — can thiệp âm tính

- **Mục đích**: chứng minh đã thử và **loại bỏ có căn cứ** các thành phần phổ biến (LLM rerank, always_category, inferred_cats, soft_filter, description enrichment, LearnedScorer, HybridScorer, union pools) — biến "không dùng" thành quyết định có bằng chứng.
- **Caveat**: chạy trên "các lát cắt phát triển" (dev slices), không phải full 348; mỗi can thiệp một cấu hình — không factorial; nhiều can thiệp → multiple comparisons không correction.

## 11. Component benchmarks (planner/executor/grounding/memory/integration datasets)

- **Mục đích**: unit-test từng thành phần (planner có sinh đúng tool calls? executor có chạy đúng args? grounding check có bắt hallucination?) — bổ sung cho eval end-to-end.
- **Dataset**: `package/evaluation/component/benchmarks/*.jsonl` — viết tay, **tiếng Anh**, nhỏ. Đây là test suite, không phải kết quả báo cáo Ch.5 — nếu hội đồng hỏi "có test unit không" thì đây là câu trả lời.

## Thứ tự ưu tiên nếu chỉ chuẩn bị được ít

1. **Q14 validation-only + adaptive analysis** — methodology, không chối được.
2. **Q13 descriptive oracle 56%** — con số cụ thể, đọc code là thấy.
3. **Multi-turn chỉ reflect_rounds hiệu lực + fixture EN/ synthetic** — code-level.
4. **Metric semantics** (item_match một phía, success vacuous, grounding default-pass).
5. **Track B raw artifact mất + relevance rule-based** — chỉ còn số trong doc.
