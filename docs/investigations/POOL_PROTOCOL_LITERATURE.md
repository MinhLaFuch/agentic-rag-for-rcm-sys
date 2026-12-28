# Evaluation protocol: literature comparison & temporal split audit

Date: 2026-11-30. Status: analysis complete; pool_eval wired into
campaign_009 exp_111; campaign reruns in flight.

## 1. Pool protocol vs cloned repos (cloned_repos/)

Verified in code, not just papers:

- **memrec** (`src/train/trainer_memrec.py:309-318`): pool = 1 target +
  (N−1) negatives from `all_items - user_history - {target}`, position
  shuffled, `n_eval_candidates` default 10. LLM reranker scores each
  candidate 0-1; vector reranker variant exists.
- **RecAI** (Microsoft `Knowledge_Plugin/.../dataset.py:32-63`):
  `leave_out_by_time_df` — per-user time-ordered leave-out with
  warm_n/split_n folds.
- **ItemRAG** (`evaluation.py:99-110`): `cur_hist[-1]` held out as test.
- **AgentCFpp**: pre-split sequential CSVs; baselines via Microsoft
  Recommenders `split_pandas_data_with_ratios(shuffle=False)`.
- **RecMind**: no public code. **iAgent/RAH/VibeMus/BiLLP/T-PRA/ECPO**:
  no temporal-split code (agent frameworks on preprocessed envs).

### Our pool_eval vs theirs — residual differences

| element | theirs | ours |
|---|---|---|
| pool construction | 1 pos + N−1 random same-domain neg, shuffled, excl. history | identical (`domain_matched` policy) |
| negative universe | whole single-domain catalog | same-domain bucket of 3-domain corpus — equivalent in-pool |
| conditioning | user history → next item | user history **+ request text** → target (superset) |
| positives per pool | exactly 1 | can be >1 — **filter to single-target rows for strict parity** |
| catalog scale | ~10k–100k | irrelevant inside fixed-size pool |

**Verdict**: `domain_matched` rows of `pool_eval.jsonl` are the
literature-comparable numbers. `global_random` is a robustness check
(easy version — domain filtering alone can score well). Report both;
headline comparison on single-target subset.

Framing for thesis: reference table, NOT leaderboard — absolute values
not directly comparable (task conditioning, corpus, domain difficulty);
state protocol equivalence explicitly.

## 2. Temporal split vs cloned repos

memrec, RecAI, ItemRAG, AgentCFpp all do per-user time-ordered
leave-out. Ours is a **global period split** (train ≤ validation ≤
test by timestamp, enforced by `check_split_temporal_order.py`) —
strictly causal, deployment-realistic, and gives dense eval coverage
(348 requests) vs their 1 valid + 1 test item per user. Not worse —
different and stronger for ablation campaigns. Terminology for thesis:
"fit / validation / holdout period" or "historical / validation /
test period" reads better than "train/val/test" (avoids DL connotation);
the protocol itself is standard recsys leave-out extended with global
as-of + causal catalog visibility.

## 3. campaign_009 status & lessons

- 8 cells `exp_000`–`exp_111` (3-bit factorial: agents/reflect/distill);
  exp_111 = shipped config + pool_eval.
- **All 6 non-baseline cells were killed by `experiment_timeout_seconds:
  7200`** — every death at exactly ~2h00m, NOT OOM (15GB host was tight
  but cells run solo). exp_000/exp_010 finished just under 2h.
- Fix pending (AFTER all reruns finish — campaign_006.yaml is inside
  `_source_fingerprint()`): bump timeout to 21600 (6h).
- Recovery: per-cell `run_agent_eval.py --resume` with saved
  `run_1/config_overlay.yaml` + bundle overlay prepended in
  `CONFIG_OVERLAY_PATH` (os.pathsep `;`). No campaign-runner timeout
  applies to direct invocation. exp_100 needed scoring only (348/348
  trajectories already saved).
- Ablation recompute: `campaign_009/_recompute_ablation.py` mirrors
  `CampaignRunner._run_ablation` (groups = run dirs with scored.jsonl,
  contrasts from campaign yaml, limits from configs/agent/ablation.yaml)
  → `campaign_009/ablation/<contrast>/{report.md,comparison.json,csv,
  disagreements.jsonl}` + patches campaign_result.json.

## 4. sha256/hashlib audit verdict

~64 files, ~500 refs. ~75% load-bearing artifact integrity/provenance
(corpus/splits/embeddings/manifests/resume identity — each maps to a
real failure mode hit: stale corpus, item_idx-space bug, mixed-protocol
trajectories). ~20% cheap provenance recording in run metadata.
Actual fat: ~10 duplicate private `_sha256_file`/`digest` helpers
(despite shared `file_hash`/`sha256_file` utils) + a few decorative
fields (e.g. base_url hash). NOT gratuitous crypto — defensible to
advisor as reproducibility infrastructure; dedup pass queued post-
campaign (fingerprint constraint).

## 5. Open items

- [ ] Finish exp_110 + exp_111 reruns (user-run, --resume)
- [ ] Run `_recompute_ablation.py` → 12 contrasts
- [ ] Bump `experiment_timeout_seconds` → 21600 in campaign_006.yaml
      (and consider campaign.yaml / campaign_ablation_norank.yaml)
- [ ] sha256 helper dedup (~10 files) — post-campaign only
- [ ] exp_111 `pool_eval.jsonl` → literature table (single-target
      subset for strict parity; both negative policies; both rankers)
- [ ] Optional: 3 single-domain evals if reviewer demands literal
      single-domain comparison
