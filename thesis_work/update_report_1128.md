# BÁO CÁO CẬP NHẬT LUẬN VĂN — 28/11/2026

Báo cáo tổng hợp toàn bộ chỉnh sửa đã áp vào luận văn so với repo hiện tại.
File luận văn đích: `thesis_work/52300145_52300150_v4.docx` (vá trực tiếp vào
`word/document.xml` của v3 — giữ nguyên pPr/rPr, OMML, hình, comment, sectPr;
`updateFields=true` để Word tự refresh mục lục).

Nguồn đối chiếu:
- `thesis_work/THESIS_DIFF.md` — danh sách thay đổi kể từ v4 gốc
- `src/docs/REPO_GUIDE.md`, `docs/investigations/EVALUATION_REPORT.md` —
  tài liệu canonical của repo (commit `261e6ab`) — **verdict mới nhất**
- `thesis_work/repo_snapshot.md` — snapshot kiến trúc repo (cập nhật cùng ngày)

---

## 1. Tóm tắt (Abstract VI/EN)

- Kho sản phẩm: 678.281 → **2.637.776** sản phẩm.
- Truy xuất: hybrid **BM25 + ANN/HNSW (SQ8), fusion RRF**; 6 loại yêu cầu
  chuẩn + descriptive opt-in.
- Kết quả headline mới: fused retrieval, ltr_reranker, VI bridge 0,08 → 0,80.

## 2. Chương 2 — Công trình liên quan

- Đoạn related work mới: **InteRecAgent, Tool-Rec, MemRec, BiLLP, T-PRA**.
- Phân loại theo taxonomy DACNTT; hệ thống đề xuất ≈ **Type 2 single**.
- Câu positioning so với các hướng trên.
- **5 tài liệu tham khảo mới** chèn đúng thứ tự bảng chữ cái
  (Chen/MemRec, Huang/InteRecAgent, Shi/BiLLP, Wang/T-PRA, Zhao/Tool-Rec).

## 3. Chương 3 — Thiết kế hệ thống

| Hạng mục | Nội dung |
|---|---|
| ItemCorpus schema v3 | thêm `brand`, `release_date`, `features`; `features` **cố ý không** đưa vào FTS5 (probe recall .639→.529); FTS5 chỉ thêm `brand` |
| FilterTool | `exclude_categories`; `relax_on_empty` |
| SoftFilterTool | **mục mới** (Heading3): hard/soft constraint, flag `agent.soft_filter`, động lực 72,5% funnel rỗng |
| LLM rerank stage | **mục mới**: `agent.rerank_stage`, rubric `{item_id,score,rationale}`, portability chain — **verdict ÂM**: thua itemknn/popularity trên 1.160 sampled pools; trajectory A/B 20W/18L (p≈0.87), hit@10 3→0, +$0.025/request → flag **OFF** |
| distill_spec | **mặc định BẬT** trong cấu hình tốt nhất (đạt tiêu chí flip từ exp_4, sửa cold_text 0.15→1.00); định nghĩa đầy đủ: LLM chuyển NL → Spec có cấu trúc trước planner, 1 lượt gọi nhỏ/request |
| user_history_context | kind-gated personalized/similar — **verdict ÂM**: personalized hit/recall@10 0.013→0.000, zero discordant wins → flag **OFF** |
| Demo | ảnh sản phẩm (`item_images.parquet` + Gallery) |
| Wording | "Sáu công cụ" → "Sáu công cụ chính" + note SoftFilterTool opt-in (2 chỗ) |

## 4. Chương 4 — Đánh giá

- Protocol evaluation suite mới: hard/soft constraint, sampled pools
  pool10/20/100 × uniform/popneg/catneg; loại `category_query_implied`.
- ORACLE baseline mới; spec metrics (`spec_*`); jev; `exclude_tools`
  ablation; multi_turn; 3 eval tracks mới.
- Env opt-in flags: `agent_eval.distill_spec`, `agent.soft_filter`,
  `agent.rerank_stage`, `agent.user_history_context`,
  `agent.availability_dates`, `descriptive_queries_path`, dense artifacts,
  vi_bridge.

## 5. Chương 5 — Kết quả thực nghiệm

Nhãn thí nghiệm **A–R** (Bảng 5.1 ánh xạ phạm vi, không lộ tên campaign/exp).
Bảng 5.4 = lưới tác tử với số liệu thật đọc từ `metrics.json`.

| Ký hiệu | Nội dung | Kết quả chính |
|---|---|---|
| (arc) | descriptive opt-in arc exp_1→exp_5 | 0,388 → **0,403** (và **0,407 trên corpus v3** — `v3_baseline/exp_1`: exclusion/unanswerable/ambiguous 1.0, cold_text 0.95, similar 0.85) |
| (N) | user_history exp_4 | 0,347, hit@10≈0 — **âm**, giữ TẮT |
| (O) | vi_translate_llm | neutral 0,357 vs 0,403 |
| (P) | protocol exp_004 | popularity HR@1=0,685 pool10_uniform; pool100_popneg phân biệt; agent_planner=0 |
| (Q) | candidate_recall exp_005 | — |
| (R) | LLM rerank stage | **âm cả 2 protocol**: pool100_uniform HR@10 0.306 vs itemknn 0.409/popularity 0.388 |

- Retrieval/ranking/VI: fused retrieval +0,0164/+0,0065 R@100,
  NDCG@10 0,00193; VI bridge 0,801 (Gate 3 PASS — `final_bottleneck_report.md`).
- Limitations: thêm kết quả âm enrichment (95,8% miss không qua tool output);
  ghi kèm caveat số v3 baseline vs campaign_005.

## 6. Chương 6

- **Đã xóa hoàn toàn** (48 blocks, kể cả 3 bảng) — nội dung demo/ch6 cũ
  không còn phù hợp trạng thái repo.

## 7. Kết luận

- Viết lại 5 đoạn theo trạng thái mới: nút thắt request-spec, trần
  catalog-cold 17%, các kết quả đã kiểm chứng.

## 8. Phụ lục A — Prompt hệ thống

- **A.1** `DISTILL_SYSTEM` nguyên văn từ `package/agents/distill.py`.
- **A.2** `planner.system_prompt` nguyên văn từ `configs/agent/prompts.yaml`
  (giữ placeholder `{tools}`, `{session_state}`, `{memory_guidance}`), gồm:
  - A.2.1 `memory_guidance` (chỉ chèn khi có MemoryTool)
  - A.2.2 `distilled_spec_block` — viết lại theo prompts.yaml mới
  - A.2.3 `retry_notice`
  - A.2.4 `reflect_notice`
  - **A.2.5** `soft_filter_block` (mới)
  - **A.2.6** `user_history_block` (mới)
  - `union.candidates` cập nhật thêm SoftFilterTool
- **A.3** `inference.system_prompt` + retry notice.
- **A.4** 5 chuỗi `reply_texts.yaml` (tiếng Việt).
- Prompt giữ nguyên tiếng Anh như mã nguồn; font 9pt; heading dùng style
  Heading1/2 có sẵn → tự vào mục lục khi refresh field.

---

## 9. Kiểm chứng kỹ thuật

- `word/document.xml` well-formed; zip OK; 35 entries.
- OMML=100, drawings=9, sectPr=5 — giống v3, không mất công thức/hình.
- `paraId` trùng = 0 (đã sửa bug clone trên `w:p` và `w:tr`).
- Comment ranges cân bằng; `comments.xml` giữ nguyên.
- `updateFields=true` giữ nguyên trong `settings.xml`.
- Script vá: `thesis_work/apply_revision.py`, `apply_diff_1128.py`,
  `apply_diff_1128b.py`, `add_distill_para.py`, `add_appendix.py`,
  `fix_appendix_pos.py` — chạy lại được.

## 10. File liên quan

| File | Vai trò |
|---|---|
| `thesis_work/52300145_52300150_v4.docx` | **Bản luận văn đầy đủ** (canonical, mọi cập nhật) |
| `Documents\52300145_52300150_v4.docx` | Bản sao trong Documents để mở/nộp |
| `Documents\52300145_52300150.docx` | Bản gốc 31/10 — **không động vào** |
| `thesis_work/THESIS_DIFF.md` | Checklist thay đổi từ repo |
| `thesis_work/repo_snapshot.md` | Snapshot kiến trúc repo 28/11 |
| `thesis_work/update_report_1128.md` | **Báo cáo này** |

## 11. Việc còn lại / lưu ý

- Mở v4 bằng Word → mục lục tự refresh (heading Ch5 đổi tên, Ch6 biến mất,
  Phụ lục A xuất hiện trong TOC).
- Ch5 Bảng 5.4 vẫn dùng số campaign_005; nếu muốn chuyển toàn bộ sang
  baseline v3 mới nhất (`v3_baseline/exp_1`, 238 requests) là một đợt viết
  lại bảng lớn hơn — chưa làm.
- Chưa render PDF (máy không có LibreOffice) — nên mở Word kiểm tra trực quan,
  đặc biệt các bảng mới dựng từ template (cột hẹp hơn bản gốc một chút).
- Các flag `agent.rerank_stage`, `agent.user_history_context`,
  `agent.soft_filter` hiện **OFF** trong cấu hình production; bài viết trình
  bày đúng là "đã triển khai, opt-in, đánh giá âm/ban đầu".
