# Local ItemRAG GPU validation on Windows

Run these stages from the repository root in PowerShell. Each invocation runs a single stage and writes its own log. The pipeline uses the fixed Toys validation cohort and the existing train artifacts under `src/experiments/paper_baselines/toys_pilot`.

## 1. Identify the local CUDA environment

```powershell
nvidia-smi
py -0p
python -c "import sys, torch; print(sys.version); print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"
```

Use an isolated virtual environment with a CUDA-enabled Torch wheel compatible with your NVIDIA driver and chosen Python version. The CUDA wheel index and installation command depend on the diagnostic output. Use the Kaggle workflow below if your Windows machine has CPU-only PyTorch. The audited GTE snapshot loaded with Transformers 5.23.0 and SentenceTransformers 5.7.0. The offline modules also need NumPy, SciPy, PyArrow, psutil, filelock, tqdm, OpenAI's Python SDK for importing untouched upstream prompt functions, and tiktoken. A tokenizer cache with `o200k_base` lets Validate count tokens with local files.

## 2. Set paths

The following are examples. Set each to your local file or directory. `$model` must contain the original model files, including `model.safetensors` and `1_Pooling/config.json`. `$checkout` must be an external clean checkout of ItemRAG at `45f41b15e39899e7e922339ec1423cfab4bdaf92`. The GTE snapshot revision is `64398e609b86432f369a09219c102a3eaa1d3c9e`.

```powershell
$python = 'D:\itemrag-local\.venv\Scripts\python.exe'
$model = 'D:\itemrag-local\itemrag-gte-64398e609b86432f369a09219c102a3eaa1d3c9e'
$checkout = 'D:\itemrag-local\ItemRAG'
$runner = '.\src\benchmarks\paper_baselines\run_itemrag_gpu.ps1'
$env:TIKTOKEN_CACHE_DIR = 'D:\itemrag-local\tokenizer-cache'
$local = @{ Python = $python; Model = $model; Checkout = $checkout }
```

The tokenizer cache needs the public `o200k_base` vocabulary under tiktoken's expected filename. If the cache is missing, prepare it once before starting the offline stages.

```powershell
New-Item -ItemType Directory -Force $env:TIKTOKEN_CACHE_DIR | Out-Null
Invoke-WebRequest -UseBasicParsing 'https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken' -OutFile (Join-Path $env:TIKTOKEN_CACHE_DIR 'fb374d419588a4632f3f557e76b4b70aebbca790')
```

## 3. Run stages explicitly

```powershell
& $runner @local -Stage Preflight
& $runner @local -Stage Fixture
& $runner @local -Stage Scale
```

Review Fixture's dense comparison report and Scale's 5k/10k runtime and VRAM. Then launch the full run separately.

```powershell
& $runner @local -Stage FullCatalog -ConfirmFullCatalog
& $runner @local -Stage Validate
```

The recommended starting configuration is FP32, encoder batch 32, score blocks of 64, and a minimum of 5 GiB free VRAM and 5 GiB available system RAM for FullCatalog. FullCatalog requires at least 4 GiB free on the output volume. Use `-BatchSize 16` if the encoder runs out of VRAM, with a fresh `-RunRoot` for the changed configuration. Specify the same `-RunRoot` for subsequent stages in that run. Lowering `-BlockRows` reduces score-buffer memory. GPU allocator and model activation requirements vary with the environment, so the minimum is a preflight bound.

Repeat the interrupted stage with the same command to resume. The runner verifies completed embedding batches through progress metadata, file hashes, item ID order, model and runtime configuration. If exact search or sampling is interrupted, it restarts those passes using verified embeddings. Completed runs are reused after output hashes are checked. Logs, `progress.json`, `semantic_report.json`, the Fixture parity report, and the Validate JSON are under `src/experiments/paper_baselines/toys_pilot/itemrag-fit/gpu/<Stage>` by default.

FullCatalog must compute top-5 for every catalog row to replay upstream's NumPy sampling stream. Only the 646 pilot rows' semantic and co-purchase results are written to disk. The Fixture tests dense equivalence on cached vectors. FullCatalog remains a blockwise adaptation because shape-dependent FP32 rounding and ties can affect neighbors and downstream RNG draws.

## 4. Include existing summaries in the offline budget

If you already have raw, provenance-matched summaries for all 646 items, supply them as a JSON object keyed by stable item ID. Use the raw completion text without ItemRAG's `Co-purchased items include:` prefix. The validator adds the upstream prefix and counts tokens from the complete ranking prompts. Without that file the budget uses measured summary input tokens and an explicit estimate for inserted summary lengths and completion tokens.

```powershell
& $runner @local -Stage Validate -Summaries 'D:\itemrag-local\existing-raw-summaries.json'
```

Share the Preflight log, Fixture parity JSON, Scale and FullCatalog semantic reports, and Validate JSON for review. Avoid sharing any API credentials.

## Kaggle GPU workflow for a CPU-only Windows machine

Use Windows for the train and validation artifacts. Use a private Kaggle Dataset to transfer the ZIP and attach it to a GPU Notebook. The ZIP contains the benchmark modules, the validation contract, and train-derived artifacts with a SHA-256 manifest. It excludes raw reviews, the test split, the upstream checkout, and model weights. The notebook fetches the pinned source and model from their public hosts. The older Windows GPU instructions above still apply to a machine with CUDA.

### Windows PowerShell

From the repository root, with the project's existing CPU Python and the pinned external ItemRAG checkout available:

```powershell
$checkout = 'D:\itemrag-local\ItemRAG'
$env:BENCHMARK_ITEMRAG_CHECKOUT = $checkout
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
Push-Location src
$p = 'experiments/paper_baselines/toys_pilot'
# Run the next two commands if these inputs need to be regenerated.
python -m benchmarks.paper_baselines prepare --output $p
python -m benchmarks.paper_baselines.itemrag_train resource $p "$p/itemrag-fit"
python -m pytest tests/test_paper_baselines.py -q
python -m benchmarks.paper_baselines.itemrag_transfer pack $p "$env:TEMP/itemrag-kaggle.zip"
Get-FileHash -Algorithm SHA256 "$env:TEMP/itemrag-kaggle.zip"
Pop-Location
```

Upload `itemrag-kaggle.zip` as a private Dataset and attach it to the Notebook. The notebook accepts extracted files and detects a single `transfer_sha256.json` under `/kaggle/input`. If the dataset preserves the ZIP, use the Linux extraction commands below and set `INPUT = BASE` in the notebook. Keep the independently recorded archive SHA for verification. Use a new ZIP filename for subsequent exports.

### Kaggle Linux

Import `ITEMRAG_KAGGLE.ipynb`, enable an NVIDIA accelerator, and enable internet for installation and public model/source download. Run one stage cell at a time. If several attached datasets contain a transfer manifest, set `INPUT` to the directory containing the intended `transfer_sha256.json`. For an archived input or a shell-only run, use the commands below. Resolve the attached Dataset's actual path with `find /kaggle/input -name itemrag-kaggle.zip` and replace `DATASET_SLUG` and `WINDOWS_ARCHIVE_SHA256`.

```bash
set -euo pipefail
nvidia-smi --query-gpu=name,driver_version,memory.total,memory.free --format=csv
python --version
free -h
df -h /tmp /kaggle/working
export BASE=/tmp/itemrag
export INPUT=/kaggle/input/DATASET_SLUG/itemrag-kaggle.zip
printf '%s  %s\n' 'WINDOWS_ARCHIVE_SHA256' "$INPUT" | sha256sum -c -
mkdir -p "$BASE"
python -m zipfile -e "$INPUT" "$BASE"
cd "$BASE"
python -m benchmarks.paper_baselines.itemrag_transfer verify "$BASE"
```

The notebook checks the Linux x86-64 Python and NVIDIA driver before installation. The pinned profile below is for Python 3.11 or 3.12 with an NVIDIA driver of at least `560.28.03`. It uses one GPU, even when two are exposed. If the hardware gate fails, switch to a compatible accelerator or wheel profile and use a fresh run directory. The CUDA smoke test below checks that the installed wheel executes a kernel on the selected GPU.

```bash
python - <<'PYTHON'
import platform, subprocess, sys
assert platform.machine() == 'x86_64' and sys.version_info[:2] in ((3, 11), (3, 12)), sys.version
rows = subprocess.check_output(['nvidia-smi', '--query-gpu=driver_version,memory.free', '--format=csv,noheader,nounits'], text=True).splitlines()
driver, vram = rows[0].split(',')
assert tuple(map(int, driver.strip().split('.'))) >= (560, 28, 3), driver
assert int(vram) >= 4096, vram
PYTHON
export CUDA_VISIBLE_DEVICES=0
python -m venv "$BASE/.venv"
export PY="$BASE/.venv/bin/python"
"$PY" -m pip install 'torch==2.9.1+cu126' --index-url https://download.pytorch.org/whl/cu126
"$PY" -m pip install -r benchmarks/paper_baselines/itemrag-kaggle-requirements.txt
"$PY" -m pip check
"$PY" -c 'import torch; assert torch.cuda.is_available(); x=torch.ones((32,32),device="cuda"); assert (x @ x)[0,0].item()==32; print(torch.__version__,torch.version.cuda,torch.cuda.get_device_name(0))'
export MODEL="$BASE/gte"
export CHECKOUT="$BASE/ItemRAG"
export RUNS=/kaggle/working/itemrag-runs
export TIKTOKEN_CACHE_DIR="$BASE/tokenizer-cache"
mkdir -p "$TIKTOKEN_CACHE_DIR"
if [ ! -d "$CHECKOUT/.git" ]; then
  git init "$CHECKOUT"
  git -C "$CHECKOUT" fetch --depth=1 https://github.com/kswoo97/ItemRAG.git 45f41b15e39899e7e922339ec1423cfab4bdaf92
  git -C "$CHECKOUT" checkout --detach FETCH_HEAD
fi
test "$(git -C "$CHECKOUT" rev-parse HEAD)" = 45f41b15e39899e7e922339ec1423cfab4bdaf92
"$PY" -c 'import os; from huggingface_hub import snapshot_download; from benchmarks.paper_baselines.itemrag_gpu import MODEL_SHA256; snapshot_download("Alibaba-NLP/gte-large-en-v1.5", revision="64398e609b86432f369a09219c102a3eaa1d3c9e", local_dir=os.environ["MODEL"], allow_patterns=list(MODEL_SHA256))'
curl -fL 'https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken' -o "$TIKTOKEN_CACHE_DIR/fb374d419588a4632f3f557e76b4b70aebbca790"
```

Run separately from `$BASE` after the setup succeeds:

```bash
common=(--contract "$BASE/contract" --model "$MODEL" --checkout "$CHECKOUT" --run-root "$RUNS")
"$PY" -m benchmarks.paper_baselines.itemrag_pipeline Preflight "${common[@]}"
"$PY" -m benchmarks.paper_baselines.itemrag_pipeline Fixture "${common[@]}"
"$PY" -m benchmarks.paper_baselines.itemrag_pipeline Scale5k "${common[@]}"
"$PY" -m benchmarks.paper_baselines.itemrag_pipeline Scale10k "${common[@]}"
```

After reviewing Scale logs and memory, launch the long stage explicitly. It performs all-row exact top-k for Step 2 replay and writes the 646 required query results.

```bash
"$PY" -m benchmarks.paper_baselines.itemrag_pipeline FullCatalog "${common[@]}" --confirm-full-catalog
"$PY" -m benchmarks.paper_baselines.itemrag_pipeline Validate "${common[@]}"
```

### Resume and retrieve outputs

Within a live session, repeat the stage with the same settings and `--run-root`. For a fresh session, first save your working outputs with the notebook version or download the `FullCatalog` stage directory. To restore, attach the saved output as an input, then copy `FullCatalog` into `/kaggle/working/itemrag-runs`. Preserve `progress.json` and all `batch-*.npz` files. Run again with the same GPU model, package versions, source bundle, batch size and block size. A changed GPU or configuration requires a fresh run root. The launcher verifies the prior batches and restores only committed ones. An interrupted exact search or Step 2 pass restarts from the completed embeddings.

Create a small results archive, excluding the embedding batch files. Use the Notebook output pane to download it and the `.sha256` file. Keep checkpoints separately if another run is needed.

```bash
cd /kaggle/working
tar --exclude='batch-*.npz' --exclude='*.lock' -czf itemrag-results.tar.gz itemrag-runs
sha256sum itemrag-results.tar.gz > itemrag-results.tar.gz.sha256
```

Then on Windows, from the download directory:

```powershell
$expected = ((Get-Content itemrag-results.tar.gz.sha256 -Raw) -split '\s+')[0]
if ((Get-FileHash itemrag-results.tar.gz -Algorithm SHA256).Hash -ine $expected) { throw 'Results archive SHA-256 mismatch' }
tar -xf itemrag-results.tar.gz
```

Review `*.run.json`, `*.log`, `semantic_report.json`, `parity-*.json`, `step2_replay.json` and the Validate report. The GPU stage report records device information, utilization snapshots when available, peak VRAM and RAM, elapsed time, runtime settings and output hashes. Validate uses the checked local tokenizer with API calls disabled. Attach provenance-matched existing summaries with `--summaries` only if they are already available offline.

## ItemRAG ranking pilot

Keep the downloaded `itemrag-results.tar.gz` and `itemrag-results.tar.gz.sha256` in the repository root. The pilot verifies the archive and uses the 50 locked validation pools from `prepare`. Run from the repository root in PowerShell with `$checkout` set to the pinned external ItemRAG checkout.

```powershell
Push-Location src
$pilotArgs = @(
    '--archive', '../itemrag-results.tar.gz',
    '--checkout', $checkout,
    '--contract', 'experiments/paper_baselines/toys_pilot',
    '--output', 'experiments/paper_baselines/itemrag_llm_pilot'
)
python -m benchmarks.paper_baselines.itemrag_pilot @pilotArgs
Pop-Location
```

For a live run, use the same working directory and arguments, add `--live`, and provide `OPENAI_API_KEY` through the environment. With a compatible provider, set `--base-url`, `--api-format`, `--summary-model`, and `--ranking-model` to the provider's supported values. Keep the provider, model, API format and output directory consistent when resuming from cache. The `metrics.json` and `predictions.json` files are written under the output directory. The local archive, generated cohort, and LLM cache and outputs are ignored by Git. Aggregate pilot metrics are recorded in the integration report.
