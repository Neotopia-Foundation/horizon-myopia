# Horizon Myopia in Coding Agents

### Budget Visibility, Patch Recovery, and Observed Regimes of Step-Budget Pressure

[![DOI](https://zenodo.org/badge/github/1482108399.svg)](https://doi.org/10.5281/zenodo.24784737)
[![Preprint PDF](https://img.shields.io/badge/Preprint-PDF%20(12%20pages)-b31b1b.svg)](https://github.com/Neotopia-Foundation/horizon-myopia/releases/download/v1.0.1/main.pdf)
[![Release v1.0.1](https://img.shields.io/badge/Release-v1.0.1-2ea44f.svg)](https://github.com/Neotopia-Foundation/horizon-myopia/releases/tag/v1.0.1)
[![Benchmark](https://img.shields.io/badge/Benchmark-SWE--bench%20Verified-blue.svg)](https://www.swebench.com/)
[![Evaluator](https://img.shields.io/badge/Grader-swebench%3D%3D4.1.0-orange.svg)](https://github.com/SWE-bench/SWE-bench)
[![Live Episodes](https://img.shields.io/badge/Valid%20Live%20Episodes-1%2C681-6f42c1.svg)](#study-ledger)

**Author:** Maksymilian Kusmierek — [Neotopia Foundation](https://github.com/Neotopia-Foundation) (`max@neotopia.foundation`)

---

## TL;DR

Default coding-agent harnesses such as `mini-swe-agent` (`swebench.yaml`) hide the remaining step budget $T - t$ from the agent and discard uncommitted edits upon `LimitsExceeded`. Prior work (Gao & Peng, ICSE 2026) showed that per-turn budget reminders improve Pass@1, but evaluated no-reminder baselines offline by assigning empty patches upon timeout.

Across **1,681 valid live episodes** (**1,580 graded non-empty patches**) spanning **Anthropic, OpenAI, and DeepSeek** models and **2 independent scaffolds** on `SWE-bench Verified` (official `swebench==4.1.0`), we separate **automatic patch recovery (`git diff` salvage)** from **step-budget visibility + wrap-up prompts**:

- On the exact same **100 disjoint `SWE-bench Verified` tasks** at $T=6$, changing *only* the evaluator's recovery rule lifts blind **OpenAI `gpt-6.2-sol`** from **`1/100` → `51/100`** (and blind **Claude Sonnet 5.5** from **`63/100` → `85/100`**).
- Adding a **10-line Jinja budget-countdown + wrap-up overlay** lifts both models to **`88/100`** — a **`+37.0 pp`** gain beyond salvage for `gpt-6.2-sol` (`37/0`, $p = 1.5 \times 10^{-11}$) vs. **`+3.0 pp`** for `claude-sonnet-5-5` (`6/3`, $p = 0.508$).
- The paired difference-in-differences is **`+34.0 pp`** (10,000-resample paired bootstrap 95% CI **`[+23.0, +45.0] pp`**).
- **Exact task-level attribution:** **All `37/37` (100%)** of `gpt-6.2-sol`'s additional resolved tasks came from the **`47/100`** blind episodes that had an **empty measured diff at termination** (`37/47 = 78.7%` resolved; while the `53` non-empty blind episodes scored `51/53` in both conditions).

<p align="center">
  <img src="paper/figures/fig4_three_regimes_2026.png" alt="Autumn-2026 Flagships and Measured Diff Attribution" width="100%">
</p>

---

## Main Result: Disjoint $n=100$ Cohort ($T=6$)

| Model (Autumn 2026) | Blind (Hard-Kill) | Blind + Auto-Submit Salvage | Countdown + Wrap-Up + Salvage | Residual Gain Beyond Salvage | 95% Newcombe Score CI | Exact McNemar $p$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **OpenAI `gpt-6.2-sol`** | `1/100` (1.0%) | `51/100` (51.0%) | **`88/100` (88.0%)** | **`+37.0 pp`** (`37` gained / `0` lost) | `[+27.0, +46.2]` | `1.5e-11` |
| **Anthropic `claude-sonnet-5-5`** | `63/100` (63.0%) | `85/100` (85.0%) | **`88/100` (88.0%)** | `+3.0 pp` (`6` gained / `3` lost) | `[-3.5, +9.8]` | `0.508` |

### Paired $3 \times 3$ Cross-Tabulation (`GPT-6.2-sol` $\times$ `Claude Sonnet 5.5`, $n=100$)

| | Claude Gain (`+1`) | Claude Same (`0`) | Claude Loss (`-1`) | **GPT Total** |
| :--- | :---: | :---: | :---: | :---: |
| **GPT Gain (`+1`)** | 3 | 33 | 1 | **37** |
| **GPT Same (`0`)** | 3 | 58 | 2 | **63** |
| **GPT Loss (`-1`)** | 0 | 0 | 0 | **0** |
| **Claude Total** | **6** | **91** | **3** | **100** |

---

## Cross-Archetype ($T=50$) & Mechanism Results

<p align="center">
  <img src="paper/figures/fig2_models_n100.png" alt="Cross-Archetype Evaluation at T=50" width="95%">
</p>

<details>
<summary><b>Click to view Budget Scaling Curve (T=25, 50, 100) & 5-Way Mechanism Ladder</b></summary>

<p align="center">
  <img src="paper/figures/fig1_budget_scaling.png" alt="Budget Scaling Curve and Cost-Accuracy Frontier" width="95%">
</p>
<p align="center">
  <img src="paper/figures/fig3_mechanism_ablation.png" alt="5-Way Mechanism Ladder on Claude Sonnet 4.6" width="85%">
</p>

</details>

---

## Drop-In 10-Line Overlay (`mini-swe-agent`)

Append to `model.observation_template` in `swebench.yaml` (full configs in [`configs/`](configs/)):

```yaml
{%- set steps_left = step_limit - n_model_calls %}
<budget>Step {{ n_model_calls }}/{{ step_limit }} ({{ steps_left }} steps remaining).</budget>
{%- if steps_left <= 10 and steps_left > 5 %}
<pacing_notice>You have {{ steps_left }} steps left. Converge on your fix and verify it soon.</pacing_notice>
{%- elif steps_left <= 5 %}
<urgent_wrap_up>CRITICAL: Only {{ steps_left }} steps remaining before hard termination (unsubmitted work will be LOST). Stop exploring immediately, finalize your best working patch, run a quick verification, and submit NOW.</urgent_wrap_up>
{%- endif %}
```

For harness designers, we recommend **two complementary defaults**:
1. **Always capture and separately report** both formally submitted patches and timeout-recovered `git diff` patches.
2. **Expose the step budget** (`<budget>` countdown + wrap-up notice) alongside patch recovery.

---

## One-Command Reproduction

Zero external dependencies beyond Python 3 standard library:

```bash
git clone https://github.com/Neotopia-Foundation/horizon-myopia.git
cd horizon-myopia
python3 scripts/reproduce_tables.py
```

Expected key output:

```text
FRESH100 Sonnet 5.5 T=6 HK        : 63/100 -> 79/100 (+16.0pp, 20/4, 95% score CI [ +6.6, +25.1], p=0.001544)
FRESH100 Sonnet 5.5 T=6 AS        : 85/100 -> 88/100 ( +3.0pp, 6/3, 95% score CI [ -3.5,  +9.8], p=0.5078)
FRESH100 GPT-6.2-sol T=6 CLEAN HK :  1/100 -> 73/100 (+72.0pp, 72/0, 95% score CI [+61.6, +79.8], p=4.235e-22)
FRESH100 GPT-6.2-sol T=6 CLEAN AS : 51/100 -> 88/100 (+37.0pp, 37/0, 95% score CI [+27.0, +46.2], p=1.455e-11)

CLEAN 100/100 GPT-6.2-sol non-empty diffs: Blind= 53 HA= 100
EXACT ATTRIBUTION: 37/37 GPT gained tasks had EMPTY measured git diff in Blind
DIFF-IN-DIFF (GPT - Claude): +34.0pp | 95% paired bootstrap CI [+23.0, +45.0]pp
```

---

## Study Ledger & Repository Structure

<a id="study-ledger"></a>

- **Total valid completed live episodes:** `1,681` (`1,329 Submitted` + `352 LimitsExceeded`; excluding `9` missing episodes across `1,690` scheduled study runs, plus `11` parser-fix reruns on Native Multi-Tool and `24` completion reruns on `gpt62sol_fresh100_blind`).
- **Graded non-empty patches (`swebench==4.1.0`):** `1,580` (`1,329` formally submitted + `251` timeout-salvaged).
- **Ungraded episodes:** `101` (`85` empty measured diffs + `16` Phase-0/HA-0 timeouts without salvage capture).

```text
├── paper/
│   ├── main.pdf                      # Final 12-page EMSE-ready preprint
│   ├── main.tex                      # LaTeX source
│   ├── references.bib                # 14 verified citations
│   └── figures/                      # Vector PDFs + high-res PNGs (Figures 1–4)
├── configs/
│   ├── horizon_aware.yaml            # Full countdown + pacing + wrap-up (T=25/50/100)
│   ├── horizon_aware_t6.yaml         # Tight-budget overlay (T=6)
│   ├── countdown_only.yaml           # Neutral per-step clock only
│   └── static_budget.yaml            # Budget stated once in system prompt
├── results/
│   ├── per_task_exp3_audit.csv       # 400-row per-task audit table (with diff_source)
│   ├── reproduced_all_v5.json        # Deterministic summary output
│   └── */runs/*_summary.json         # Raw official swebench==4.1.0 JSON reports
├── scripts/
│   └── reproduce_tables.py           # Zero-dependency reproduction script
└── *_task_ids*.json                  # Exact SWE-bench Verified task lists
```

---

## Citation

```bibtex
@misc{kusmierek2026horizonmyopia,
  title  = {Horizon Myopia in Coding Agents: Budget Visibility, Patch Recovery, and Observed Regimes of Step-Budget Pressure},
  author = {Kusmierek, Maksymilian},
  year   = {2026},
  doi    = {10.5281/zenodo.24784737},
  url    = {https://doi.org/10.5281/zenodo.24784737},
  howpublished = {Neotopia Foundation Preprint, \url{https://github.com/Neotopia-Foundation/horizon-myopia}}
}
```
