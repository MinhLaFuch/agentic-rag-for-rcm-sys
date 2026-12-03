# InteRecAgent 50-request ranking baseline

This runner applies the one-turn fixed-candidate ranking setup to the locked
`toys_pilot` contract. It uses the existing 50 validation requests, `pool10_uniform`,
the ordered interaction histories and candidate titles, and the shared evaluator.
The output is saved as `predictions.json` and `metrics.json`. Responses are cached
per model, request, pool, prompt, and manifest so an interrupted run can resume.

The paper's one-turn ranking evaluation uses one positive item and 19 sampled
negative items, then reports NDCG@20. This project runner uses the existing pool
of one positive and nine negatives, so the directly comparable result is an
adapted pool-10 ranking result. The runner prompts using InteRecAgent's one-turn
ranking task framing. It does not load the upstream planner, retrieval tools, or
SASRec checkpoint. Treat it as a paper-protocol adaptation rather than an exact
reproduction of the full InteRecAgent system.

## Run through a third-party API

The provider must expose an OpenAI-compatible API. Set its API key and base URL
in PowerShell, then select the endpoint format supported by that provider.

```powershell
$env:OPENAI_API_KEY = 'your-provider-api-key'
$env:OPENAI_BASE_URL = 'https://your-provider.example/v1'

python -m benchmarks.paper_baselines.interecagent `
  --contract experiments/paper_baselines/toys_pilot `
  --output experiments/paper_baselines/toys_pilot/interecagent `
  --model 'provider-model-id' `
  --api-format chat `
  --live
```

Use `--api-format responses` when the provider supports the Responses API. The
base URL must end at the API root, such as `/v1`, without `/chat/completions` or
`/responses`. You can pass it explicitly with `--base-url` instead of setting
`OPENAI_BASE_URL`.

Omit `--live` to validate the contract and print the planned request count
without sending API calls. Add `--request-limit 2` for a two-request live smoke
run before the full 50-request run.
