 # Báo cáo tích hợp benchmark Toys_and_Games

**Trạng thái ItemRAG.** Đã xác minh lại phép so sánh ghép cặp trên pilot 50 request. Lượt 100 request dừng ở bước tạo summary. Cache khớp 651/1.243 item và chưa có request nào đủ summary để xếp hạng.


Ngày 30/11/2026. Project `retrival_reranking` tại `554e0cb59cb4e3bd4c91ffc4095aa05f0e65d222`. Code benchmark nằm trong [`src/benchmarks/paper_baselines`](src/benchmarks/paper_baselines/), ở working tree. ItemRAG `45f41b15e39899e7e922339ec1423cfab4bdaf92` và Microsoft RecAI `0959ecb05b0794748426e73e6efc1b6b35ec433d` được kiểm tra từ checkout ngoài repository. Encoder `Alibaba-NLP/gte-large-en-v1.5` pin tại `64398e609b86432f369a09219c102a3eaa1d3c9e` theo metadata SHA từ Hugging Face. Không có kết quả main benchmark, test set hoặc LLM API call trong đợt này.

## Hợp đồng dữ liệu

`manifest.json` sinh c?c b? b?ng l?nh `prepare` lưu 50 request validation và ba pool cố định. Hash chuẩn hóa của manifest là `a54174c765189b2eae759c98a5be9d0f3a9b5e510db1b1c22d8dff0d5204cd38`. Builder đối chiếu SHA-256 của train, validation, `user2id` và `item2id` với stage 3 manifest `multi_domain_v2_audit_20261030`, producer `e83bf33f30728408ccd93b27a8f117e545e59038`. Cutoff train `1617737606134`, cutoff validation `1651701127817`. Catalog v2 join theo `original_item_id` sau khi lọc `domain == Toys_and_Games`. `parent_asin` của split v2 chứa tiền tố domain.

- Dùng warm catalog gồm item đã xuất hiện trong train và có title. Metadata snapshot chỉ cung cấp title, cộng với số interaction tính từ train cho popularity. Các trường aggregate metadata và review text nằm ngoài input của benchmark này.
- Dùng seed 42, lọc một phần deterministic user ID để giới hạn bộ nhớ tạo cohort, lấy event validation sớm nhất theo `(timestamp, item_idx)` mỗi user và bỏ target đã có trong lịch sử train. Toàn bộ history trước cutoff là interaction Toys. Pilot có 42 case history ≤4 và 8 case history ≥5. Định nghĩa cohort này ưu tiên warm item, có lịch sử và target mới với user.
- Pool 10/20/100 có một target, các negative khác nhau, uniform trên catalog hợp lệ sau khi loại lịch sử và target. Shuffle deterministic riêng theo request và kích thước pool. Ground truth chỉ đi vào validator và grader. Title và summary của mỗi candidate dùng cùng quy tắc, không truyền cờ target vào prompt hoặc cache. Snapshot title không có lịch sử thay đổi để xác minh as-of.
- Toàn bộ train Toys có 11.657.379 interaction, 6.107.487 user và 622.928 item. Warm catalog có 622.899 item. Giảm số request eval không giảm phạm vi train. ItemRAG fit exporter áp dụng điều kiện title cho catalog, số interaction bị loại sẽ được in khi chạy exporter trên bundle thật.

## Adapter và verification

| Phần | Đã triển khai và kiểm tra | Còn thiếu |
|---|---|---|
| Ranking evaluator | Dùng `ranking_metrics_at_k` hiện có. Kiểm tra target duy nhất, eligibility, temporal history, pool identity, permutation và denominator. Lỗi/missing được chấm 0 trên toàn cohort. Bỏ HR khi cutoff bằng hoặc vượt kích thước pool. | Kết quả full-catalog retrieval và agent metrics cần runner riêng. |
| ItemRAG adapted | Fit exporter chỉ đọc train. Adapter append bản sao của event train cuối để `[:-1]` của step 2 giữ nguyên toàn bộ prefix train. Không thay mã source. Step 1 wrapper pin revision khi upstream dựng encoder và kiểm tra budget của ma trận dense. Step 2 chạy script upstream và gieo seed ở subprocess. Prompt summary/ranking gọi hàm gốc, đổi vị trí 1-based về stable ID và ghi khóa provenance cho summary. | Export train thật chưa chạy. Encoder, embedding cache, generation/cache persistence và pilot LLM chưa xác minh. Cần triển khai exact blockwise hoặc chạy upstream dense trên máy đủ tài nguyên. |
| InteRecAgent | Xuất gallery Feather và crosswalk cho 622.899 item, ID bắt đầu từ 1, giữ 0 cho padding. Có CLI probe checkout và báo trạng thái resources. | Gallery mới có title và train popularity. Chưa có settings/SQL tool replay, ItemCF artifact, checkpoint UniRec SASRec, planner trace hay runtime ranking. Chưa có kết quả biến thể dùng project tools. |

Kiểm tra license ItemRAG tại checkout đã pin chưa tìm thấy file license. Code benchmark chỉ gọi checkout ngoài repository. InteRecAgent dùng license MIT theo audit.

Python 3.12.2, PyTorch `2.5.1+cpu`, CUDA unavailable. `py -3.9` không tìm thấy runtime, Docker client không kết nối được engine. Probe `app.py --help` trên Python sẵn có exit 1 do `torchao` tham chiếu `torch.int1`. Checkout thiếu cả ba resource settings `game`, `movie`, `beauty_product`. Môi trường upstream 3.9 và SASRec no-position checkpoint vẫn là điều kiện cho InteRecAgent.

Smoke tests chạy với checkout ItemRAG đã pin, **4 passed**. Bao gồm adapter pickle, gallery ID, scorer và denominator, target handling, step 2 gốc qua nhánh weighted sampling, prompt gốc và mapping. Fixture có query 1 với hai lần co-purchase item 2 cùng các neighbor 3, 6 và 5 có trọng số 1. Seed 42, K=2 cho `[2, 5]`, held-out fixture item 7 vắng mặt trong retrieved lists. Các prompt được dựng offline. Pytest autoload bị lỗi plugin LangSmith trên môi trường local. Lệnh kiểm tra dùng `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`.

## Pilot và tài nguyên

[`pilot.json`](src/experiments/paper_baselines/toys_pilot/pilot.json) là kết quả **independent train popularity**, tie-break theo thứ tự ứng viên đã shuffle. Tất cả dùng đúng 50 request, 0 lỗi và pool cố định. Chưa có số đo ItemRAG hoặc InteRecAgent.

| Protocol | HR@1 | HR@5 | NDCG@5 | NDCG@10 | NDCG@20 | MRR |
|---|---:|---:|---:|---:|---:|---:|
| pool10_uniform | .680 | .960 | .833 | .845 | — | .795 |
| pool20_uniform | .520 | .840 | .703 | .749 | .754 | .677 |
| pool100_uniform | .260 | .660 | .463 | .495 | .521 | .422 |

Chuẩn bị manifest và catalog mất 50,076 s ở lần chạy đã đo. Chấm cả ba pool từ catalog nén mất 2,255 s. Host có 16,89 GB RAM và khoảng 3,89 GB available lúc kiểm tra. Chưa đo peak RSS. Hai ma trận cosine float32 của step 1 cần 3.104.025.313.608 bytes, khoảng 3,10 TB. Với giả định 1.024 chiều, riêng embeddings float32 cần khoảng 2,55 GB. Upper bound co-purchase từ event counts trước lọc title là 68.794.402 ordered pairs. Chưa đo GPU throughput, latency API hoặc chi phí API thực tế.

Pool10 có 646 item duy nhất trong union của candidate và tối đa 10 history item mỗi case. Nếu chạy đúng một summary mỗi item và một ranking mỗi case, cold cache có tối đa 696 call, gồm 646 summary và 50 ranking. Pool20 và pool100 tương ứng có 1.146 và 5.130 item cần summary. Dự toán chi phí cần token count từ prompt thật, giới hạn output và đơn giá theo deployment lúc chạy. Chi phí API thực tế đợt này bằng 0.

## Lệnh tái lập offline

Chạy từ `src`. `prepare` tạo lại manifest và catalog nén từ artifact cục bộ. Catalog nén và gallery là artifact tái tạo và được ignore tại thư mục output. `score` nhận JSON array các record `request_id`, `pool`, `ranking` theo stable ID.

```powershell
python -m benchmarks.paper_baselines prepare --output experiments/paper_baselines/toys_pilot
python -m benchmarks.paper_baselines pilot --output experiments/paper_baselines/toys_pilot
python -m benchmarks.paper_baselines export-gallery --output experiments/paper_baselines/toys_pilot
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
$env:BENCHMARK_ITEMRAG_CHECKOUT = '<pinned-checkout>'
python -m pytest tests/test_paper_baselines.py -q
```

## Quyết định

**Go** cho harness offline và cohort warm-item 50 case. **No-Go** cho main benchmark 500–1.000 case đến khi hai baseline hoàn thành validation pilot. Ưu tiên semantic retrieval exact theo block, đối chiếu top-k và tie trên fixture với bước 1 gốc, sau đó chạy step 2 với tất cả lịch sử train hợp lệ và tạo dự toán pool10 từ prompt thực tế. Song song ở cấp kế hoạch, dựng Python 3.9 riêng cho InteRecAgent, xác minh resource sample và cấu hình SASRec không positional embedding trước khi chạy tool trace. Track full catalog và agent cần giữ denominators riêng với ranking pool.

## ItemRAG offline validation — 30/11/2026

**No-Go for the ItemRAG pilot.** Full train export, co-purchase and temporal checks passed. Exact blockwise search matched the pinned Step 1 on 256 real GTE-encoded titles. Full-catalog GTE encoding and the combined retrieval pass with those embeddings remain unverified. The earlier ItemRAG status above describes the first integration pass. This section records the follow-up. All processing used train and the fixed validation cohort, with zero LLM calls and zero test-set reads.

### Training integrity and Step 2 parity

Step 1 reads title descriptions and uses normalized title embeddings, dot product, self masking and Torch top-k. Its interaction tuple element does not enter the score. Step 2 processes `history[:-1]` before forming ordered permutations. The appended event in `write_fit_pickle` is transport padding for this upstream slice. That pickle must never be used as the source for popularity or other unsliced statistics. The real export `train_events.npz` stores original chronological events without the padding. `co_purchase.npz` stores a sparse matrix formed as `X.T @ X - diag(popularity)` where `X` contains per-user item counts. This removes pairing an event with itself while preserving pairs between separate events for the same item. The Step 2 fixture verifies direct-first union order and weighted sampling against the pinned script. The adapter uses one seeded NumPy stream over requested query IDs in ascending order. A full upstream pass advances its stream over the entire catalog, so sampled lists can differ under the same seed even with identical weights.

| Check | Result |
|---|---:|
| Original Toys train events | 11,657,379 |
| Exported events | 11,657,222 |
| Excluded events outside the titled catalog | 157 |
| Exported users | 6,107,422 |
| Stable catalog items | 622,899 |
| Additional exact `(user, item, timestamp)` duplicate rows | 0 |
| Ordered co-purchase pairs, including multiplicity | 68,792,238 |
| Ordered pairs between distinct events for the same item | 61,914 |
| Nonzero co-purchase entries | 62,034,858 |
| Maximum train timestamp | 1617737606134 |
| Export and co-purchase build | 131.16 s, 1.99 GB peak working set |

The exporter compared every eligible row's stable item ID and ASIN, checked the cutoff and verified exact popularity equality against the contract. Co-purchase weights summed to the independent sequence-length identity `sum(n * (n-1))`. Checksums and provenance are in the [train report](src/experiments/paper_baselines/toys_pilot/itemrag_train_report.json). Artifact SHA-256 values are `5432f12669c623265e6356370236898062fda7fd0dc3bee87cf1f8ca4a0b2afe` for `train_events.npz` and `e7a87bc29c60fe2cf2c3f500cc0e9ef365d2a7eb2ef4ac9bc2e18172de21db52` for `co_purchase.npz`.

### Exact blockwise search

The benchmark uses row blocks of 64. Every query scores the entire declared search universe and applies Torch top-k after self masking. The only dense item-by-item reference was the controlled 256-item upstream parity fixture. It injected the same cached vectors into the pinned Step 1 encoder boundary and ran its original scoring script. SHA `45f41b15e39899e7e922339ec1423cfab4bdaf92` and GTE revision `64398e609b86432f369a09219c102a3eaa1d3c9e` were verified. The weight file SHA-256 is `fe6e4200b833d5332b7c61859d7f4ff204211b1583d732353efe1b7594176cf2`. No ANN index was used.

| Encoder and real title count | Encode + model load | Exact search | Score block | Peak process RAM | Pinned Step 1 agreement |
|---|---:|---:|---:|---:|---|
| Pinned GTE, 256 | 173.14 s | 0.036 s | 65.5 kB | 3.09 GB | 256/256 ordered lists, overlap@5 1.000 |
| Character n-gram diagnostic, 5,000 | Shared 8.15 s | 1.54 s | 1.28 MB | Shared 613 MB | 256-row parity fixture gave 256/256 ordered lists |
| Character n-gram diagnostic, 10,000 | Shared 8.15 s | 5.07 s | 2.56 MB | Shared 613 MB | Same 256-row parity fixture |

The character n-gram diagnostic uses actual Toys titles and 1,024-dimensional float32 vectors to time the exact search kernel. It measures implementation feasibility independently of the GTE encoding time. It cannot establish GTE retrieval quality. The 10,000-title GTE run used batch size 128 and 10 CPU threads. It completed 19/79 batches in 11m03s and peaked at 3.81 GB. I stopped it during encoding with approximately 28 minutes remaining according to the progress estimate. It produced no 5k/10k GTE search result. Python was 3.12.2 on Windows, with CPU-only PyTorch `2.9.1+cpu`, Transformers `5.23.0` and SentenceTransformers `5.7.0` in a temporary dependency directory. The base environment's Torch `2.5.1` did not satisfy Transformers, and an old `torchvision` import failed with `operator torchvision::nms does not exist`. The recorded attempts succeeded after hiding unrelated optional audio and image packages from the text-only subprocess. The main project environment was untouched.

Full-catalog float32 embeddings require 2.55 GB on disk. A 64-query score block across 622,899 items requires 159.46 MB, plus model, BLAS buffers and process overhead. The 646 pilot item queries require about 0.82 TFLOP of dot products, versus about 795 TFLOP for all pairs. The CPU run suggests roughly 40 hours to encode 622,899 titles if throughput scales linearly from a 39-minute 10k run estimate. This assumes similar title lengths and hardware utilization. Full-catalog runtime was not measured. `--full-catalog` writes embeddings to a disk-backed array and searches only the 646 pilot query items against every eligible item. That mode is implemented and awaits a GPU run.

### Offline retrieval and API budget

The offline runner checked hashes, cutoff, stable item IDs and all 50 manifest histories against the original event artifact. It confirmed that no request's held-out target appeared in its train history. A warm target remains eligible for retrieval through real training events of other users. No held-out event entered the graph. Each retrieved list had unique eligible IDs, excluded its query item and stayed within 50 neighbors.

| Offline run | Semantic universe | Co-purchase catalog | Queries | Empty lists | Summary input tokens | Runtime / peak RAM |
|---|---:|---:|---:|---:|---:|---|
| Direct co-purchase | — | 622,899 | 646 | 63 | 583,083 | 27.22 s / 1.59 GB |
| Character n-gram diagnostic + co-purchase | 10,000 | 622,899 | 646 | 0 | 928,711 | 40.03 s / 1.60 GB |

Token counts use the actual upstream summary prompt on each retrieved list and local `o200k_base`. The 50 ranking templates contain 28,738 base tokens with empty summaries and 649 summary insertions. A cold-cache run would issue 646 summary calls and 50 ranking calls. With planning assumptions of 128 output tokens per summary and 64 per ranking, the diagnostic workload estimates approximately **$0.18** before chat framing and caching. The published per-million uncached input/output rate assumptions are $0.10/$0.40 for GPT-4.1 nano and $0.40/$1.60 for GPT-4.1 mini. The full GTE prompt budget remains pending because the neighbor lists can change. Actual API cost was $0. [Published prices](https://openai.com/index/gpt-4-1/)

### Reproduction commands and next gate

From `src`, with `$checkout` pointing to a readable checkout at the pinned SHA and `$model` to the local audited GTE snapshot. `$env:TIKTOKEN_CACHE_DIR` points to the local cache containing `o200k_base`. Test on a text-only Python environment with the versions above. The original 10k run used `--threads 10` and the default counts. The first full train run called `build_train` directly with the same arguments now exposed by the CLI. Seven regression tests passed, including source hash rejection, transport padding, genuine repeated events, weighted sampling parity and exact search. GitNexus query could not run in the local sandbox because npm access failed.

```powershell
$p = 'experiments/paper_baselines/toys_pilot'
$o = "$p/itemrag-fit"
python -m benchmarks.paper_baselines.itemrag_train resource $p $o
python -m benchmarks.paper_baselines.itemrag_semantic $p fixture "$o/title-fixture" --fixture-encoder --threads 4
python -m benchmarks.paper_baselines.itemrag_semantic $p $model "$o/gte-fixture" --counts 256 --threads 4
python -m benchmarks.paper_baselines.itemrag_parity $checkout "$o/gte-fixture/embeddings_256.npz" --count 256
python -m benchmarks.paper_baselines.itemrag_parity $checkout "$o/title-fixture/embeddings_10000.npz" --count 256
python -m benchmarks.paper_baselines.itemrag_offline $p $o $checkout
python -m benchmarks.paper_baselines.itemrag_offline $p $o $checkout --semantic "$o/title-fixture/semantic_10000.npz" --title-fixture
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
$env:BENCHMARK_ITEMRAG_CHECKOUT = $checkout
python -m pytest tests/test_paper_baselines.py -q
```

Run the 5k/10k and full-catalog GTE paths on a compatible GPU and validate the exact 646-query results before approving the pilot. Use `python -m benchmarks.paper_baselines.itemrag_semantic $p $model "$o/full-gte" --full-catalog --encoder-device cuda --search-device cuda` for the full run. Then pass `--semantic "$o/full-gte/semantic_622899.npz"` to `itemrag_offline` to validate the real lists and update the cost estimate without API calls.

## ItemRAG Windows GPU handoff — 30/11/2026

### Verified by Codex

- Verified the untouched upstream checkout at `45f41b15e39899e7e922339ec1423cfab4bdaf92`, the local GTE snapshot file checksums for revision `64398e609b86432f369a09219c102a3eaa1d3c9e` and both train artifact hashes. Checked the Python CLI arguments with `--help` and parsed the PowerShell runner. The runner rejected `FullCatalog` without `-ConfirmFullCatalog` before loading a model.
- **Nine regression tests passed.** On a synthetic 70-item catalog with stable nonconsecutive IDs, repeated training events and weighted sampling, the sparse replay matched the original Step 2 neighbor lists at catalog positions 0, 35 and 69. Sampling only those three rows reproduced the first list and diverged at positions 35 and 69. The checkpoint regression confirmed batch reuse and rejection of changed ID order and a corrupted batch.
- FullCatalog now preserves the sorted catalog order of the fit pickle and advances the seeded NumPy stream for every row using the real weight distribution. It scores all 622,899 semantic query rows in blocks and retains the 646 pilot results. Earlier estimates for semantic search over just 646 queries do not apply to this new replay mode. FullCatalog has roughly 795 TFLOP of score arithmetic. FP32 rounding and ties can differ between dense upstream and blockwise CUDA and can propagate into subsequent draws. This remains an adapted variant. The Step 2 regression establishes parity when semantic inputs are identical.
- Validate now accepts a JSON object of existing raw summaries keyed by stable item ID. It applies the upstream prefix and counts tokens from the actual ranking prompt, including history and insertion positions. In the absence of such a file it uses actual summary prompt tokens and an estimated 132 input tokens per ranking insertion, 128 output tokens per summary, and 64 per ranking. The report includes the raw summaries file hash when present. Budget assumptions use published per-million uncached input/output prices of $0.10/$0.40 for GPT-4.1 nano and $0.40/$1.60 for GPT-4.1 mini, checked November 30, 2026. It assumes a cold cache, one call per item or case, no retries and excludes message framing. Actual spend was $0. [Pricing source](https://openai.com/index/gpt-4-1/)

### Failed or blocked

The PowerShell runner reached Preflight using a temporary smoke-test venv. It reported Python 3.12.2, CPU-only Torch 2.5.1, `torch.version.cuda=None`, `cuda_available=False`, and no `nvidia-smi` data, then exited 1 as expected. The local machine report is ignored by Git. User-side Python, driver and VRAM diagnostics are needed to give an exact CUDA dependency installation command.

### Verified on the user's machine

Pending user-supplied logs and artifacts. The Codex smoke results above were obtained in the Codex execution environment.

### Awaiting user execution

`Preflight`, `Fixture`, `Scale`, `FullCatalog` and `Validate` are documented in the [Windows setup guide](src/benchmarks/paper_baselines/ITEMRAG_GPU_SETUP.md). FullCatalog requires an explicit independent invocation. A resumed run verifies its inputs, settings, implementation hashes and committed batches. It resumes embedding batches and repeats any interrupted score or RNG replay pass. GPU timings, peak VRAM and the ranking budget with actual summaries remain pending. The ItemRAG pilot remains **No-Go** until the real full-catalog outputs and offline validation report are verified.

## CPU-only Windows preparation and Kaggle GPU handoff — 30/11/2026

**Verified in Codex.** The Windows CPU suite passed all nine tests with the pinned ItemRAG checkout. A transfer ZIP built from the real pilot inputs was extracted outside the repository and all 18 files passed SHA-256 verification. The portable entrypoint exposed separate `Scale5k` and `Scale10k` commands, and rejected `FullCatalog` without explicit confirmation. The extracted offline validator loaded without the production package. The Kaggle notebook code cells compiled. PyTorch's public index contains the pinned Linux x86-64 CUDA 12.6 Torch 2.9.1 wheels for Python 3.11 and 3.12. The notebook checks the actual NVIDIA driver and runs a CUDA matrix multiply after installation.

Windows retains CPU preparation, train export, co-purchase construction, integrity verification and the regression suite. The PowerShell wrapper delegates to `itemrag_pipeline.py`, which writes a separate log and machine-readable status per attempt. The Kaggle transfer holds benchmark code, the fixed validation contract and the original train-derived files. The package contains no test split or raw reviews. Each GPU stage validates the model, checkout, and train hashes. FullCatalog uses exact FP32 blockwise scoring and catalog-order Step 2 RNG replay. The launcher verifies committed batch hashes and the saved configuration on resume, and hashes final results and logs. The notebook full-run toggle defaults to `False`.

**Awaiting Kaggle execution.** The actual accelerator, pinned dependency installation, GPU Fixture, 5k and 10k Scale runs, FullCatalog, GPU telemetry and final offline Validate remain pending. The existing No-Go remains in effect until the full-catalog outputs and validation report are checked. No FullCatalog job or LLM API calls were made in Codex. Follow the [Kaggle setup and transfer instructions](src/benchmarks/paper_baselines/ITEMRAG_GPU_SETUP.md) and [notebook](src/benchmarks/paper_baselines/ITEMRAG_KAGGLE.ipynb).


## K?t qu? x?c minh t? Kaggle

?? ??i chi?u SHA-256 c?a `itemrag-results.tar.gz` (`faf4e5ae32898ced5c8611d6a7c965dbfeb6f11f7d02b1c1fd88dede8304b970`) v?i file checksum. Ki?m tra th?m 20 hash c?a log v? artifact trong archive. Preflight, Fixture, Scale5k, Scale10k, FullCatalog v? c? hai l??t Validate ??u b?o ho?n t?t. Hai b?o c?o Validate c? c?ng hash c?a danh s?ch truy xu?t. C?c checkpoint embedding ??y ?? n?m ngo?i archive xu?t k?t qu?, n?n vi?c ??i chi?u ??c l?p d?a tr?n artifact top-k, Step 2 replay, manifest v? log ?? cung c?p.

- Fixture tr?n Tesla T4 kh?p 256/256 danh s?ch top-5 c? th? t? v?i Step 1 ?? pin. Scale5k v? Scale10k m?t l?n l??t 63,7 v? 103,4 gi?y theo semantic report.
- FullCatalog x? l? 622.899 item. GTE encoding, exact blockwise search v? Step 2 replay ho?n t?t trong kho?ng 2 gi? 36 ph?t. RAM ??nh 5,08 GB v? VRAM ??nh theo b? nh? Torch c?p ph?t 4,65 GB. M?i tr??ng Kaggle d?ng `torch 2.9.1+cu126`. Log c? c?nh b?o `sitecustomize` thi?u `wrapt` trong l??t Fixture, sau ?? b?o c?o parity v?n ho?n t?t v? c? hash kh?p.
- ??i chi?u manifest validation c?c b? v? k?t qu? Kaggle x?c nh?n ??ng 50 request, 646 query item ID, 5 semantic neighbors h?p l? v? kh?c nhau cho m?i query, c?ng 2?50 co-purchase neighbors h?p l? sau khi replay to?n b? catalog.
- Validate ??c t?nh 646 l??t t?o summary v? 50 l??t ranking, t?ng kho?ng **0,17 USD** theo gi? ??nh cold cache v? ?? d?i output trong b?o c?o ch?y. X?c minh offline n?y ch?a t?o summary, ranking LLM hay ch? s? ch?t l??ng recommendation.

**Go cho pilot ranking 50 request tr?n `pool10_uniform`.** D?ng danh s?ch truy xu?t ?? xu?t ?? t?o v? cache 646 summary, r?i ch?m 50 ranking tr?n ??ng pool ?? kh?a. L??t g?i LLM c?n ???c th?c hi?n khi ng??i d?ng cho ph?p. Gi? k?t qu? d??i t?n bi?n th? ItemRAG d?ng exact blockwise v? catalog-order replay. Ch?a c? s? li?u pilot ?? quy?t ??nh ch?y main benchmark.

## Kết quả pilot ItemRAG có LLM

Pilot `itemrag_exact_blockwise_replay` hoàn tất trên 50 request validation với `pool10_uniform`. Cả 50 kết quả xếp hạng hợp lệ. Hai bước tóm tắt và xếp hạng dùng `gpt-5. -luna` qua Responses API của nhà cung cấp bên thứ ba. Điểm được tính lại từ `predictions.json` và khớp với `metrics.json`. ItemRAG và train popularity dùng cùng manifest `a54174c765189b2eae759c98a5be9d0f3a9b5e510db1b1c22d8dff0d5204cd38` và cùng pool.

| Metric | ItemRAG | Train popularity |
|---|---:|---:|
| HR@1 | 0,2800 | 0,6800 |
| HR@5 | 0,7800 | 0,9600 |
| NDCG@5 | 0,5377 | 0,8328 |
| NDCG@10 | 0,6097 | 0,8455 |
| MRR | 0,4878 | 0,7951 |

ItemRAG xếp target đầu tiên ở 14/50 request. Train popularity đạt 34/50. Cache chứa 696 phản hồi hoàn tất với 4.197.678 input token và 376.847 output token theo số liệu nhà cung cấp trả về. Phí thực tế chưa được đối chiếu với hóa đơn. Lượt chạy kết thúc ghi nhận 4.765 giây, gồm lần tiếp tục từ cache sau gián đoạn. Các điểm trên mô tả cohort warm-item 50 request và cấu hình LLM của pilot này.

## So sánh ghép cặp RankTool và ItemRAG

Tất cả phương pháp xếp hạng cùng 50 request validation `Toys_and_Games` và cùng 10 ứng viên từ `pool10_uniform`. Mỗi request có một target. RankTool dùng `BaselineScorer` của project với artifact ItemKNN `k=20` đã được hàm nạp kiểm tra. ItemKNN được fit trên `train_core` của bundle đa miền. Khi chấm, scorer lấy lịch sử train Toys trong manifest. Các item ngoài fit core nhận điểm 0. Mỗi pool giữ thứ tự đã khóa để xử lý hòa điểm. Có 146/500 vị trí ứng viên nằm trong fit core và 44/50 request có tín hiệu CF. ItemRAG dùng full train Toys, full warm catalog và `gpt-5.6-luna` qua API tương thích Responses. Phạm vi fit khác nhau giữa hai phương pháp là một giới hạn của pilot.

| Phương pháp | HR@1 | HR@5 | NDCG@5 | NDCG@10 | MRR |
|---|---:|---:|---:|---:|---:|
| RankTool ItemKNN | 0,700 | 0,880 | 0,799 | 0,840 | 0,790 |
| ItemRAG | 0,280 | 0,780 | 0,538 | 0,610 | 0,488 |
| Train popularity | 0,680 | 0,960 | 0,833 | 0,845 | 0,795 |

RankTool đạt 35/50 top-1 hit so với 14/50 của ItemRAG. Chênh lệch ghép cặp HR@1 là +42 điểm phần trăm, CI bootstrap 95% từ +24 đến +58 điểm phần trăm. So với train popularity, chênh lệch HR@1 là +2 điểm phần trăm, CI từ −4 đến +10 điểm phần trăm. Bootstrap lấy mẫu lại 50 request ghép cặp 10.000 lần với seed 42. Kết quả đầu ra lưu tại `src/experiments/paper_baselines/toys_pilot/paired_ranktool_pilot.json`.

Tái lập từ `src` với output pilot ItemRAG đã có:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.paper_baselines.compare_ranktool --contract experiments/paper_baselines/toys_pilot --itemrag experiments/paper_baselines/itemrag_llm_pilot --output experiments/paper_baselines/toys_pilot/paired_ranktool_pilot.json
```

Để chạy nghiên cứu chính, khóa trước cohort temporal lớn hơn, pool, seed và metric chính. Mốc đề xuất là 500 request, pool 10 và 20 theo request ghép cặp, đồng thời báo theo nhóm popularity của target và độ phủ fit core. Cần tạo lại Step 2 replay và cache LLM cho các query mới. Trên cohort mới, fit hoặc ghi rõ phạm vi fit của từng phương pháp, giữ train popularity và thêm ItemRAG title-only dùng cùng LLM để đo đóng góp của enrichment. Báo retrieval và end-to-end agent trên track riêng với candidate budget và universe đã khóa. Pilot này chỉ đo RankTool và ItemRAG trên pool đã cấp, chưa có số đo end-to-end hoặc InteRecAgent. Lượt so sánh này chỉ đọc validation và train artifacts, không gọi thêm API.

## Benchmark ch?nh v? t?i l?p ItemRAG Toys

Benchmark project da khoa 500 request validation Toys bang seed 42, bo 50 request pilot dau tien trong thu tu da khoa. Kiem tra truc tiep xac nhan hai cohort khong trung user. Manifest SHA-256 `aa79ca9cecf75bd121c631c78132662bcaf34fcf0a817b0262d208a9d0107f9b`. Pool chinh `pool10_uniform` co 6.201 item can enrichment, gom ca history va candidates. Pham vi fit cua RankTool la train_core da mien, con train artifacts cua ItemRAG la Toys. Do day la phep so sanh theo cau hinh hien co.

| 500 request | HR@1 | HR@5 | NDCG@5 | NDCG@10 | MRR |
|---|---:|---:|---:|---:|---:|
| RankTool ItemKNN | 0.468 | 0.798 | 0.646 | 0.711 | 0.621 |
| Train popularity | 0.516 | 0.880 | 0.714 | 0.754 | 0.675 |

Chenh lech HR@1 cua RankTool so voi popularity la -4,8 diem phan tram, bootstrap ghep cap 95% [-7,4; -2,2]. ItemRAG 500 request cho ket qua Kaggle moi va luot LLM moi. ZIP dau vao nam o `src/experiments/paper_baselines/toys_main/itemrag-main-kaggle.zip`. Upload Dataset rieng, chon dung thu muc `INPUT` trong notebook va dung thu muc `RUNS` rieng. Sau Preflight, Fixture va Scale10k, chay FullCatalog va Validate. Cohort 6.201 query vuot suc chua cua Scale5k. FullCatalog can tinh lai Step 2 va xuat danh sach cho 6.201 query. Bo du lieu train da duoc tai su dung theo checksum.

Sau khi tai ket qua Kaggle ve, dat archive va checksum canh nhau duoi `toys_main`. Lenh benchmark tu `src` voi `$checkout` la checkout ItemRAG da pin:

```powershell
$p = 'experiments/paper_baselines/toys_main'
.\.venv\Scripts\python.exe -m benchmarks.paper_baselines.itemrag_pilot --contract $p --archive "$p/itemrag-results.tar.gz" --checkout $checkout --output "$p/itemrag_llm"
```

Khi dry-run in dung 500 request va 6.201 summary jobs, truyen cau hinh provider da dung o pilot va `--live` de chay. Sau do chay:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.paper_baselines.compare_ranktool --contract $p --itemrag "$p/itemrag_llm" --output "$p/comparison.json"
```

Tai lap paper tren Toys dung lich su va summaries do tac gia phat hanh, evaluator goc tai SHA da pin, target o vi tri 1 va negative sampler goc. Dry-run tao dung 1.000 prompt tu 19.026 user va 14.718 item. Script ghim SHA-256 cua release ZIP va ho tro ba lan chay. Ranking model mac dinh la `gpt-4.1-mini`. Model thay the, gioi han output, hoac dung summaries phat hanh thay vi sinh lai la nhung dieu kien can ghi trong bao cao. Thu tu user lay 1.000 dong dau giong evaluator cong bo. Chua xac minh ba lan chay paper dung chinh xac cung danh sach user hoac cung model snapshot.

```powershell
.\.venv\Scripts\python.exe -m benchmarks.paper_baselines.reproduce_itemrag --archive "$p/itemrag-author-data.zip" --checkout $checkout --output "$p/paper_release"
```

Dry-run khong goi API. Them `--live --runs 3` khi co quyen truy cap model. Se co 3.000 luot ranking neu cache trong. Buoc nay tai lap ket qua ranking Toys voi summaries phat hanh, can them ket qua cold-start, cac domain con lai va cac baseline goc neu muon doi chieu toan bo bang cua paper.

## Kiểm tra cache của lượt ItemRAG 100 request

Kiểm tra offline trên 100 request đầu của manifest `toys_main` với `pool10_uniform`. Archive Kaggle và provenance của Step 2 replay đã được xác minh. Đối chiếu cache theo prompt upstream, provenance của từng item, model `gpt-5.6-luna`, endpoint và định dạng Responses.

| Kiểm tra | Kết quả |
|---|---:|
| Item cần summary | 1.243 |
| Item có summary khớp cache | 651 (52,37%) |
| Request có đủ summary cho lịch sử gần đây và toàn bộ ứng viên | 0/100 |
| Request có thể chấm ranking từ lượt này | 0/100 |

Ít nhất một summary còn thiếu ở từng request. Request gần hoàn tất nhất thiếu một summary. Cache cung cấp số đo độ phủ summary cho lượt 100 request. HR, NDCG và MRR của lượt này chưa xác định.

Chạy lại `compare_ranktool` offline trên manifest `toys_pilot` và predictions ItemRAG đã lưu cho 50 request. Kết quả tính lại khớp metrics và khoảng tin cậy trong `paired_ranktool_pilot.json`. Trên cùng 50 request và pool 10 ứng viên, HR@1 là 0,700 cho RankTool ItemKNN, 0,680 cho train popularity và 0,280 cho ItemRAG. Chênh lệch RankTool so với ItemRAG là 42 điểm phần trăm, CI bootstrap ghép cặp 95% từ 24 đến 58 điểm phần trăm. Đây là kết quả pilot fixed-pool trên validation. Cỡ mẫu 50 và phạm vi train khác nhau giữa các phương pháp giới hạn khả năng khái quát. Số lượt gọi LLM trong lần kiểm tra này là 0.
