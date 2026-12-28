"""Recompute campaign_009 ablation contrasts after manual --resume reruns.

Mirrors CampaignRunner._run_ablation: groups = {exp_name: [run_1 dir]} for
every cell that has scored.jsonl; contrasts from campaign_006.yaml;
limits from configs/agent/ablation.yaml. Writes to campaign_009/ablation/
and patches campaign_result.json's ablation block.

Run from src/:  .venv/Scripts/python.exe experiments/agent_eval/campaigns/campaign_009/_recompute_ablation.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

import yaml

from package.evaluation.ablation import get_ablation_limits, run_ablation_contrasts

SRC = Path(__file__).resolve().parents[4]
CAMP = SRC / "experiments" / "agent_eval" / "campaigns" / "campaign_009"

cfg = yaml.safe_load(open(SRC / "configs" / "eval" / "campaign_006.yaml", encoding="utf-8"))
contrasts = cfg["ablation"]["contrasts"]

# groups: every experiment whose run_1 has scored.jsonl
groups = {}
for exp in cfg["experiments"]:
    name = exp["name"]
    run_dir = CAMP / name / "run_1"
    if (run_dir / "scored.jsonl").exists():
        groups[name] = [run_dir]
    else:
        print(f"SKIP {name}: no scored.jsonl")

print(f"{len(groups)}/8 cells ready")
summary = run_ablation_contrasts(
    limits=get_ablation_limits(),
    groups=groups,
    contrasts=contrasts,
    output_dir=CAMP / "ablation",
)
print(f"Ablation: {summary['status']} -> {summary['output_dir']}")
for name, st in summary["contrasts"].items():
    suffix = "" if st["status"] == "ok" else f" ({st.get('error')})"
    print(f"  {name}: {st['status']}{suffix}")

# patch campaign_result.json ablation block if present
res_path = CAMP / "campaign_result.json"
if res_path.exists():
    res = json.loads(res_path.read_text(encoding="utf-8"))
    res["ablation"] = summary
    res_path.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print("patched campaign_result.json ablation block")
