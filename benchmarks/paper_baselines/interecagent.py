"""Prepare and run the InteRecAgent one-turn fixed-candidate ranking baseline.

This adapter preserves the paper's one-turn ranking task on the project's
locked candidate pools. It prompts the pinned InteRecAgent ranking interface
with recent interaction titles and all candidates, then scores stable item IDs
with the shared evaluator.
"""

import argparse
import json
import os
import re
import time
from pathlib import Path
from urllib.parse import urlsplit

from .contract import digest
from .evaluator import evaluate, validate

PROTOCOL = "pool10_uniform"


def export_gallery(catalog, output):
    """Export a deterministic gallery and one-based InteRecAgent ID crosswalk."""
    import pyarrow as pa
    import pyarrow.feather as feather

    output.mkdir(parents=True, exist_ok=True)
    ordered = sorted(catalog)
    crosswalk = {item: index for index, item in enumerate(ordered, start=1)}
    gallery = pa.table(dict(id=list(crosswalk.values()), title=[catalog[i][1] for i in ordered],
                            visited_num=[catalog[i][2] for i in ordered]))
    feather.write_feather(gallery, output / "items.feather")
    (output / "id_crosswalk.json").write_text(json.dumps(crosswalk), encoding="utf-8")
    return crosswalk


def startup_probe(checkout, python):
    from .upstream import verify_checkout

    verify_checkout(checkout, "interecagent")
    app = checkout / "InteRecAgent"
    result = __import__("subprocess").run([str(Path(python).resolve()), "app.py", "--help"], cwd=app,
                                          capture_output=True, text=True, timeout=60)
    resources = {domain: (app / "resources" / domain / "settings.json").is_file()
                 for domain in ("game", "movie", "beauty_product")}
    return dict(exit_code=result.returncode, stdout=result.stdout, stderr=result.stderr, resources=resources)


def ranking_prompt(case, pool, catalog):
    history = [catalog[item][1] for _, item in case["history"][-10:]]
    candidates = [catalog[item][1] for item in pool]
    numbered = "\n".join(f"{index}. {title}" for index, title in enumerate(candidates, start=1))
    history_text = "\n".join(f"- {title}" for title in history) or "(no prior items)"
    return (
        "You are the ranking component of InteRecAgent, a conversational recommender. "
        "Rank every candidate for the user using the user's recent interaction history. "
        "Return only a JSON array of candidate numbers, ordered from best to worst. "
        "Include every number exactly once. Do not add explanations.\n\n"
        f"Recent interaction history:\n{history_text}\n\n"
        f"Candidates:\n{numbered}"
    )


def parse_ranking(text, pool):
    match = re.search(r"\[[\s\S]*?\]", text)
    if not match:
        raise ValueError("Response did not contain a JSON ranking array")
    values = json.loads(match.group(0))
    if (not isinstance(values, list) or len(values) != len(pool)
            or any(not isinstance(value, int) or isinstance(value, bool) for value in values)
            or sorted(values) != list(range(1, len(pool) + 1))):
        raise ValueError("Response must rank every candidate position exactly once")
    return [pool[position - 1] for position in values]


def cached_completion(client, cache_dir, model, prompt, provenance, api_format, reasoning_effort):
    from .contract import digest

    key = digest([model, prompt, provenance, api_format, reasoning_effort])
    path = cache_dir / f"{key}.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    if api_format == "responses":
        options = {"reasoning": {"effort": reasoning_effort}} if reasoning_effort else {}
        response = client.responses.create(model=model, input=prompt, store=False, **options)
        text = response.output_text or ""
    else:
        options = {"reasoning_effort": reasoning_effort} if reasoning_effort else {}
        response = client.chat.completions.create(
            model=model, temperature=0,
            messages=[{"role": "user", "content": prompt}], **options,
        )
        text = response.choices[0].message.content or ""
    if not text.strip():
        raise RuntimeError("InteRecAgent ranking model returned an empty response")
    usage = response.usage.model_dump() if response.usage else None
    record = dict(text=text, model=response.model, usage=usage)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(record), encoding="utf-8")
    temporary.replace(path)
    return record


def run_benchmark(contract_dir, output_dir, *, model, base_url=None, api_format="chat",
                  reasoning_effort=None, live=False, request_limit=None):
    from .itemrag_train import load_contract

    manifest, catalog = load_contract(contract_dir)
    validate(manifest, catalog, PROTOCOL)
    all_cases = manifest["requests"]
    cases = all_cases[:request_limit] if request_limit is not None else all_cases
    if not cases or (request_limit is not None and request_limit < 1):
        raise ValueError("request_limit must be positive")
    if len(all_cases) != manifest.get("cohort_selection", {}).get("count", manifest["config"]["pilot_size"]):
        raise ValueError("Manifest request count differs from its cohort selection")

    output_dir.mkdir(parents=True, exist_ok=True)
    eval_manifest = dict(manifest, requests=cases)
    jobs = [(case, case["pools"][PROTOCOL], ranking_prompt(case, case["pools"][PROTOCOL], catalog))
            for case in cases]
    print(json.dumps(dict(requests=len(jobs), protocol=PROTOCOL, model=model,
                          api_format=api_format, live=live, manifest_sha256=digest(manifest))), flush=True)
    if not live:
        return
    if not os.environ.get("OPENAI_API_KEY"):
        raise ValueError("Set OPENAI_API_KEY before using --live")
    if base_url:
        parsed = urlsplit(base_url)
        if (parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username is not None
                or parsed.query or parsed.fragment or parsed.path.endswith(("/responses", "/chat/completions"))):
            raise ValueError("Use a provider API base URL without credentials, query parameters or endpoint suffix")

    from filelock import FileLock
    from openai import OpenAI

    cache_dir = output_dir / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    predictions = []
    invalid = []
    usage_total = {"input_tokens": 0, "output_tokens": 0}
    start = time.perf_counter()
    with FileLock(str(output_dir / "run.lock"), timeout=0), OpenAI(base_url=base_url, max_retries=0, timeout=90) as client:
        for index, (case, pool, prompt) in enumerate(jobs, start=1):
            provenance = dict(manifest=digest(manifest), request_id=case["request_id"],
                             pool=pool, method="interecagent_one_turn_ranking")
            record = cached_completion(client, cache_dir, model, prompt, provenance, api_format, reasoning_effort)
            usage = record.get("usage") or {}
            usage_total["input_tokens"] += usage.get("input_tokens", usage.get("prompt_tokens", 0)) or 0
            usage_total["output_tokens"] += usage.get("output_tokens", usage.get("completion_tokens", 0)) or 0
            try:
                ranking = parse_ranking(record["text"], pool)
                predictions.append(dict(request_id=case["request_id"], pool=pool, ranking=ranking))
            except (ValueError, json.JSONDecodeError):
                invalid.append(case["request_id"])
            if index % 10 == 0 or index == len(jobs):
                print(f"Ranked {index}/{len(jobs)}", flush=True)

    metrics = evaluate(eval_manifest, catalog, PROTOCOL, predictions)
    metrics.update(method="interecagent_one_turn_ranking_adapter", protocol=PROTOCOL,
                   manifest_sha256=digest(manifest), cohort="manifest_prefix",
                   cohort_request_ids=[case["request_id"] for case in cases], invalid_response_ids=invalid,
                   model=model, api_format=api_format, reasoning_effort=reasoning_effort,
                   api_usage=usage_total, elapsed_seconds=time.perf_counter() - start,
                   implementation_note=("Fixed-pool one-turn ranking adapter using InteRecAgent's task framing. "
                                        "The upstream planner/tools/SASRec are not run by this adapter."))
    (output_dir / "predictions.json").write_text(json.dumps(predictions, indent=2), encoding="utf-8")
    (output_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contract", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--model", default="gpt-5.6-luna")
    parser.add_argument("--base-url", default=os.environ.get("OPENAI_BASE_URL"))
    parser.add_argument("--api-format", choices=["chat", "responses"], default="responses")
    parser.add_argument("--reasoning-effort", choices=["none"])
    parser.add_argument("--request-limit", type=int)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    run_benchmark(args.contract, args.output, model=args.model, base_url=args.base_url,
                  api_format=args.api_format, reasoning_effort=args.reasoning_effort,
                  live=args.live, request_limit=args.request_limit)


if __name__ == "__main__":
    main()
