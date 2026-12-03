# Horizon Myopia in Coding Agents

**Paper:** *Horizon Myopia in Coding Agents: Budget Visibility, Patch Recovery, and Observed Regimes of Step-Budget Pressure*  
**Author:** Maksymilian Kusmierek (Neotopia Foundation, `maksymilian@neotopia.foundation`)  
**Release:** `v1.0.0` — PDF: [`paper/main.pdf`](paper/main.pdf)  
**Benchmark & Harness:** `princeton-nlp/SWE-bench_Verified`, official `swebench==4.1.0` (`FAIL_TO_PASS` + `PASS_TO_PASS`), `mini-swe-agent==2.4.6`, and an independent Native Anthropic Multi-Tool scaffold.

## Key Result (Disjoint $n=100$ Cohort, $T=6$)

| Model | Blind (Hard-Kill) | Blind + Auto-Submit Salvage | Countdown + Wrap-Up + Salvage | Residual Gain Beyond Salvage |
| :--- | :---: | :---: | :---: | :---: |
| **OpenAI `gpt-6.2-sol`** | `1/100` | `51/100` | **`88/100`** | **`+37.0 pp`** (`37/0`, 95% score CI `[+27.0, +46.2]`, $p=1.5\times 10^{-11}$) |
| **Anthropic `claude-sonnet-5-5`** | `63/100` | `85/100` | **`88/100`** | `+3.0 pp` (`6/3`, 95% score CI `[-3.5, +9.8]`, $p=0.508$) |

- **Paired difference-in-differences ($\Delta_{\text{GPT}} - \Delta_{\text{Claude}}$):** **`+34.0 pp`** (10,000-resample paired bootstrap 95% CI **`[+23.0, +45.0] pp`**).
- **Exact task-level attribution:** All **`37/37` (100%)** additional resolved tasks for `gpt-6.2-sol` came from the `47/100` blind episodes that had an empty measured diff at termination (`37/47 = 78.7%` resolved; `51/53` in both conditions on non-empty blind diffs).
- **Full study ledger:** `1,681` valid completed live episodes (`1,329 Submitted` + `352 LimitsExceeded`), `1,580` graded non-empty patches (`1,329` submitted + `251` salvaged), `101` ungraded (`85` empty measured diffs + `16` Phase-0/HA-0 timeouts without salvage capture).

## One-Command Reproduction

```bash
python3 scripts/reproduce_tables.py
```

This zero-dependency Python 3 script deterministically reproduces all table counts, exact two-sided McNemar $p$-values, Newcombe (1998) Method 10 paired score 95% CIs, the 10,000-resample paired bootstrap CI, the `37/37` empty-diff attribution, and the 400-row per-task audit table [`results/per_task_exp3_audit.csv`](results/per_task_exp3_audit.csv).

## Repository Contents
- `paper/main.pdf` — Final 12-page EMSE-ready preprint (`main.tex`, `references.bib`, `figures/*.pdf`)
- `configs/` — Verbatim YAML overlays (`horizon_aware.yaml`, `horizon_aware_t6.yaml`, `countdown_only.yaml`, `static_budget.yaml`)
- `*_task_ids*.json` — Exact `SWE-bench Verified` task lists (initial 30, batch 2A 70, initial 100, disjoint fresh 100, 24 completion reruns)
- `results/per_task_exp3_audit.csv` — 400-row per-task audit table with explicit `diff_source` (`submitted_patch`, `salvaged_git_diff`, `empty`)
- `results/*/runs/*_summary.json` — Raw official `swebench==4.1.0` evaluation reports for all arms
- `scripts/reproduce_tables.py` — Deterministic reproduction script
