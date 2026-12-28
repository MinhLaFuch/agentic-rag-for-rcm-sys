# Descriptive-kind failure autopsy — v3 baseline exp_1/run_1

Run: `experiments/agent_eval/v3_baseline/exp_1/run_1` (238 requests, planner agent,
`historical_static_catalog` metadata policy, `distill_spec` on, inference_mode=template).
Probe: `investigations/descriptive_autopsy/autopsy.py` (offline; replays recorded
FilterTool `applied_filters` against a replica of the policy's temp `items` /
`item_categories` schema to test target/filter satisfaction). Full per-request
data: `stats.json`.

## Headline numbers

- 86 descriptive requests; `task_success` = 35/86 = **0.407** (51 failures).
- `task_success` for descriptive = `plan_valid AND steps_ok AND non-empty
  recommendations` (`score_layer2_interaction.py`) — a **process metric**;
  it does not require any held-out target to be recommended.
- Failure-stage distribution (request-level, furthest point reached):

| Stage | n | % of 51 fails | What it means here |
|---|---:|---:|---|
| SPEC | 18 | 35% | Planner/distiller emitted a `categories_any` name that does not exist in the catalog → FilterTool/SearchTool `tool_error` on step 1, cascade `bad_reference` on LookupTool, `answer_status=tool_error`, 0 recs. |
| PLAN | 27 | 53% | Plan produced no tool calls: 22× `ask_user` clarifications (all with `spec.uncategorized_ok=true` — the spec explicitly permitted uncategorized search, the planner asked anyway), 2× other clarifies, 3× RankTool invalid args (`user_id=''` or invented `'unknown'`). |
| RETRIEVE | 6 | 12% | FilterTool/SearchTool `query exceeded the time budget` on over-broad fallback queries; all 6 had `category_unverified` specs. |
| FILTER_RANK | 0 | 0% | No failure had a target retrieved-then-dropped (and see data caveat below). |
| ANSWER | 0 | 0% | No failure reached a composed answer over an empty/failed pipeline. |

Root-cause attribution (blends stage + cause): **46/51 failures (90%) trace to
specification/distillation** — 18 invalid catalog categories invented by the
distiller (`category_leaf` == offending category in 15/18), 22 clarifies
triggered by `category_unverified` specs that nonetheless said
`uncategorized_ok=true`, 6 timeouts on unverified-category fallback queries.
Only **5/51 are pure planner errors** (2 clarifies, 3 RankTool arg errors).

## Critical data caveat: descriptive targets are misaligned

`hit_rate@10 = 0` for **all 86** descriptive requests and
`task_success_relevant = False` for all 86 — but this is **structural, not a
retrieval signal**. The held-out `targets` do not correspond to the query text:

- `descriptive_queries.jsonl` keys queries by `item_idx`, but its index space has
  **zero overlap** with the `item2id` indices of the items the queries actually
  describe (`target_query_translations.jsonl`). Verified the run used the
  current mapping (`mapping_hash` 8cf6e2a4… matches `config.yaml`).
- Example: `descriptive-sparse-0` asks for "Skylanders Trap Team mini figure
  two-pack"; its scored target idx 898 resolves to `Video_Games::B095BQDNRC` =
  a **Logitech G502 mouse**. The Skylanders item (`B00NETKFJU`) is idx 778.
- Spot-check of 15 random requests: every target title is unrelated to the
  query (Bluetooth speaker query → ViewSonic monitor; Joy-Con grip query →
  Avolusion hard drive; etc.).

Likely cause: `investigations/retrieval_benchmark/build_descriptive_queries.py`
consumed `targets.parquet` (now absent) whose `item_idx` fallback did not match
the final `item2id.json` (regenerated 2026-11-28, before the run). The eval
request builder (`build_requests.py:144-154`) uses the scrambled `item_idx`
both as `targets` and to resolve the user, so each request pairs a real query
with an unrelated held-out item of some user.

**Consequence:** recall/hit/MRR and `task_success_relevant` are meaningless for
descriptive in this run; `task_success` (process health) is the only valid
signal. The "target presence" stage analysis (RETRIEVE = target in tool
outputs) is likewise moot — targets were never what the query asked for.

## Representative failures

1. **SPEC — invented category kills the pipeline** (`descriptive-warm-0`):
   "game phiêu lưu kinh dị giải đố … Switch, dạng mã tải về" → distilled spec
   `category_leaf="Nintendo Switch Games"` (catalog has `Nintendo Switch`,
   `Nintendo DS`, `Nintendo NES`). SearchTool `tool_error`, LookupTool
   `bad_reference` cascade, template error answer, 0 recommendations.
   18 requests die exactly here (e.g. `microSD Cards`→`Micro SD Cards`,
   `Soundbars`→`Sound Bars`, `TV Remote Controls`, `HDMI Switches`,
   `Bluetooth Trackers`, `Sports & Outdoors`).

2. **PLAN — clarify despite `uncategorized_ok=true`** (`descriptive-warm-3`):
   "bộ sưu tập đá quý, khoáng vật, hóa thạch cho bé 6 tuổi" → spec leaf
   `Geology Kits` flagged `category_unverified`, `uncategorized_ok=true`, yet
   `plan=[]` and `ask_user` asks the user to confirm a category. 22 requests
   share this pattern — the single largest failure bucket. The spec handed the
   planner an explicit fallback and the planner didn't take it.

3. **RETRIEVE — timeout on over-broad fallback** (`descriptive-warm-32`):
   "tivi 65 inch kèm loa thanh và loa siêu trầm" → leaf `65-inch TVs`
   unverified → planner issued broad domain queries; SearchTool hit the SQL
   time budget. All 6 timeouts had unverified spec categories.

4. **PLAN — invalid rank args after successful retrieval**
   (`descriptive-warm-29`, `descriptive-sparse-24`, `descriptive-warm-16`):
   FilterTool succeeded (100 Electronics candidates), then RankTool failed —
   `user_id=''` (×2) or invented `user_id='unknown'` — LookupTool cascaded.
   Recommendations were still produced (fallback path) but `steps_ok<1` →
   `task_success=False`.

5. **Contrast — what a "success" looks like** (`descriptive-sparse-0`):
   FilterTool `domain∈{Toys_and_Games,Video_Games} + title_contains=Skylanders`,
   order by popularity, limit 100 → LookupTool → 10 recommendations,
   `task_success=True`. All 35 successes are this shape: FilterTool (+optional
   LookupTool) only.

## Tool-path observations

- SearchTool (semantic path) was called only **6 times in all 86 requests and
  failed every time** (3 invalid categories, 3 timeouts). The semantic leg is
  effectively dead for descriptive; FilterTool (SQL) is the only working
  retrieval path (58 calls), usually with `domain`-only or
  `domain + title_contains` filters and `limit` 20–100 ordered by
  popularity/rating proxies.
- RankTool ran only 5 times; all 5 failed on args (empty/invented `user_id`).
- 23 failures have `n_steps=0` (pure clarify); the rest die on step 1–2.

## Verdict

The evidence **strongly supports an upstream specification bottleneck**, and
sharpens it: descriptive requests die almost entirely **before or at the spec →
plan → first-tool-call boundary**, not at ranking or answer composition.

- 0/51 failures reached FILTER/RANK or ANSWER stages.
- 90% of failures trace to the distillation/spec stage producing catalog-
  invalid or unverifiable category labels; the two dominant proximate modes
  are (a) planner passing the invented `category_leaf` verbatim into
  FilterTool/SearchTool → guaranteed `tool_error` (18), and (b) planner
  clarifying instead of using the spec's own `uncategorized_ok` fallback (22).
- The 6 RETRIEVE timeouts are also spec-caused (unverified category →
  unconstrained domain scan).
- Retrieval itself (FilterTool top-N) never even gets a chance to lose a
  *relevant* item in the failure set; in the success set, targets are
  unrelated anyway (data bug above).

Two independent upstream defects dominate: (1) the distiller invents plausible
but non-existent catalog category names instead of falling back to
`uncategorized_ok` search or verified parent categories; (2) the planner
ignores `uncategorized_ok=true` and asks the user. Fixing ranking is irrelevant
to this kind's score.

## Artifacts

- `autopsy.py` — probe script (offline; needs corpus sqlite + item2id +
  availability parquet; ~5 min due to COUNT(*) replays).
- `stats.json` — per-request classifications, causes, filter-match evidence,
  aggregate counts, `root_cause_attribution_failed`, `critical_data_finding`.
