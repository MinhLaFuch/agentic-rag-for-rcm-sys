#!/usr/bin/env bash
# Wait for exp_110 + exp_111 rerun metrics, then recompute ablation.
# Gives up waiting after 6h and recomputes with whatever exists.
cd "C:/Users/ph181/Documents/Repositories/agentic-rag-for-rcm-sys/src"
CAMP="experiments/agent_eval/campaigns/campaign_009"
deadline=$(( $(date +%s) + 21600 ))

while :; do
  ok100=$(test -f "$CAMP/exp_110/run_1/metrics.json" && echo 1 || echo 0)
  ok111=$(test -f "$CAMP/exp_111/run_1/metrics.json" && echo 1 || echo 0)
  echo "$(date +%H:%M:%S) exp_110=$ok100 exp_111=$ok111"
  [ "$ok100" = 1 ] && [ "$ok111" = 1 ] && break
  [ "$(date +%s)" -gt "$deadline" ] && { echo "deadline reached, proceeding anyway"; break; }
  sleep 300
done

echo "=== running ablation recompute $(date) ==="
.venv/Scripts/python.exe "$CAMP/_recompute_ablation.py"
echo "=== watcher done $(date) ==="
