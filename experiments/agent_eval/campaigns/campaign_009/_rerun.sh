#!/usr/bin/env bash
# Sequential --resume reruns for campaign_009 cells killed by the 7200s
# campaign_runner timeout (not OOM). Replicates campaign_runner env exactly:
# CONFIG_OVERLAY_PATH = bundle overlay + cell fragment (bundle first),
# EVAL_BUNDLE_PROFILE = multi_domain profile.
set -u
cd "C:/Users/ph181/Documents/Repositories/agentic-rag-for-rcm-sys/src"

# load .env (KEY=VALUE, strip CRLF)
while IFS= read -r line; do
  line="${line%$'\r'}"
  [[ "$line" =~ ^[A-Za-z_][A-Za-z0-9_]*= ]] && export "$line"
done < .env

export CORPUS_IN_MEMORY=0 PYTHONIOENCODING=utf-8 PYTHONPATH=.
SRC="C:/Users/ph181/Documents/Repositories/agentic-rag-for-rcm-sys/src"
export EVAL_BUNDLE_PROFILE="$SRC/configs/profiles/multi_domain.profile.yaml"
BUNDLE_OVERLAY="$SRC/configs/profiles/multi_domain.overlay.yaml"

for cell in exp_100 exp_001 exp_011 exp_101 exp_110 exp_111; do
  FRAG="$SRC/experiments/agent_eval/campaigns/campaign_009/$cell/run_1/config_overlay.yaml"
  if [ -f "experiments/agent_eval/campaigns/campaign_009/$cell/run_1/metrics.json" ]; then
    echo "=== $cell SKIP (already scored) $(date) ==="
    continue
  fi
  export CONFIG_OVERLAY_PATH="$BUNDLE_OVERLAY;$FRAG"
  echo "=== $cell start $(date) ==="
  .venv/Scripts/python.exe scripts/evaluation/run_agent_eval.py \
    --eval-on validation --domain Video_Games --domain Toys_and_Games --domain Electronics \
    --resume > "experiments/agent_eval/campaigns/campaign_009/_rerun_$cell.log" 2>&1
  rc=$?
  echo "=== $cell exit=$rc $(date) ==="
done
echo "=== ALL DONE $(date) ==="
