# campaign_009 — Mermaid diagrams (reference; DOCX uses tables instead)

## 1. Ablation — 8-cell 3-bit factorial

Naming: `exp_<agents><reflect><distill>` — each digit 0=off / 1=on.

```mermaid
flowchart TB
    subgraph FACTORIAL["campaign_009 — 3-bit factorial (348 req/cell, validation)"]
        direction TB
        A0["agents: planner (0) / planner_memory (1)"]
        R0["reflect_rounds: 0 / 1"]
        D0["distill_spec: 0 / 1"]
    end

    subgraph PLANNER["agents = planner"]
        P00["exp_000<br/>r0 d0 → desc 0.000"]
        P01["exp_001<br/>r0 d1 → desc 0.561"]
        P10["exp_010<br/>r1 d0 → desc 0.000"]
        P11["exp_011<br/>r1 d1 → desc 0.867"]
    end

    subgraph MEMORY["agents = planner_memory"]
        M00["exp_100<br/>r0 d0 → desc 0.000"]
        M01["exp_101<br/>r0 d1 → desc 0.617"]
        M10["exp_110<br/>r1 d0 → desc 0.000"]
        M11["exp_111 = SHIPPED<br/>r1 d1 → desc 0.857"]
    end

    P00 -.->|"+distill"| P01
    P10 -.->|"+distill"| P11
    M00 -.->|"+distill"| M01
    M10 -.->|"+distill"| M11
    P01 -.->|"+reflect (only if distill ON)"| P11
    M01 -.->|"+reflect (only if distill ON)"| M11
```

Key findings (paired contrasts, 348 requests, 10k bootstrap, McNemar):

- **distill_spec is load-bearing**: descriptive task_success 0.000 → 0.561–0.867
  (+0.56 to +0.87, p<0.001) in every reflect×memory cell; without it the kind
  sits at the tool_error floor. Also rescues unanswerable in 3/4 cells.
- **reflect_rounds interacts**: +0.24 to +0.31 **only when distill is ON**
  (exp_001→exp_011: 0.561→0.867; exp_101→exp_111: 0.617→0.857); zero effect at
  the distill-off floor.
- **planner_memory hurts exclusion**: −0.43 to −0.78 vs planner in all four
  cells (p<0.001) — memory biases toward history-consistent items, colliding
  with exclusion constraints. No gain anywhere else either.

## 2. Framework pipeline (simplified)

```mermaid
flowchart LR
    REQ["Ngôn ngữ tự nhiên<br/>(VI)"] --> PLANNER["Planner (LLM)<br/>optional: MemoryTool"]
    PLANNER --> DISTILL{"distill_spec ON?"}
    DISTILL -->|yes| SPEC["Spec có cấu trúc<br/>(kind, category, price,<br/>exclusions, seed...)"]
    DISTILL -->|no| PLAN["Kế hoạch hành động"]
    SPEC --> PLAN
    PLAN --> TOOLS["Retrieval paths:<br/>SQL / semantic / ItemCF<br/>+ Filter / SoftFilter / Rank / Lookup"]
    TOOLS --> REFLECT{"reflect_rounds<br/>bước lỗi?"}
    REFLECT -->|có| REPLAN["Lập lại kế hoạch<br/>(kèm báo lỗi)"]
    REPLAN --> TOOLS
    REFLECT -->|xong| RERANK{"rerank_stage ON?"}
    RERANK -->|OFF (default)| ANS["Recommendation +<br/>câu trả lời (template/LLM)<br/>+ grounding check"]
    RERANK -->|ON (đã đo: âm)| ANS
```

Shipped config = distill_spec + availability_dates + exclude_categories +
prompt v3 + spec_category_repair + reflect_rounds ON; rerank_stage,
soft_filter, user_history_context OFF (negative results, see thesis B.1/B.3).
