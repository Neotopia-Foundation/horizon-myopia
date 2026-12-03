"""Deterministic reproduction script for all tables, Newcombe paired score 95% CIs,
exact McNemar p-values, and per-task audit CSV (v5 EMSE/TMLR preprint)."""
from __future__ import annotations
import csv
import json
import math
from collections import Counter
from pathlib import Path

R = Path("results")


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return 0.0, 1.0
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return max(0.0, center - half), min(1.0, center + half)


def newcombe_paired_ci(a: int, b: int, c: int, d: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Newcombe (1998) Method 10 hybrid score 95% CI for paired difference p2 - p1.
    a=both_pass, b=arm2_only(gained), c=arm1_only(lost), d=both_fail."""
    n = a + b + c + d
    p1 = (a + c) / n
    p2 = (a + b) / n
    l1, u1 = wilson(a + c, n, z)
    l2, u2 = wilson(a + b, n, z)
    denom = math.sqrt((a + c) * (b + d) * (a + b) * (c + d))
    if denom == 0:
        phi = 0.0
    else:
        num = max(0.0, abs(a * d - b * c) - n / 2.0)
        phi = math.copysign(num / denom, a * d - b * c)
    dl = math.sqrt(max(0.0, (p2 - l2) ** 2 - 2.0 * phi * (p2 - l2) * (u1 - p1) + (u1 - p1) ** 2))
    du = math.sqrt(max(0.0, (u2 - p2) ** 2 - 2.0 * phi * (u2 - p2) * (p1 - l1) + (p1 - l1) ** 2))
    diff = p2 - p1
    return round(max(-1.0, diff - dl) * 100.0, 1), round(min(1.0, diff + du) * 100.0, 1)


def paired_full(all_ids, s1, s2) -> dict:
    S = set(all_ids)
    s1, s2 = set(s1) & S, set(s2) & S
    a = len(s1 & s2)
    b = len(s2 - s1)
    c = len(s1 - s2)
    d = len(S - s1 - s2)
    n = len(S)
    m, k = b + c, min(b, c)
    p = 1.0 if m == 0 else min(1.0, 2 * sum(math.comb(m, i) for i in range(k + 1)) / (2 ** m))
    lo, hi = newcombe_paired_ci(a, b, c, d)
    return {"n": n, "n1": len(s1), "n2": len(s2), "g": b, "l": c, "diff_pp": round((b - c) / n * 100.0, 1), "ci95": [lo, hi], "p": p}


def main() -> None:
    p0 = json.loads((R / "phase0/runs/phase0_summary.json").read_text())
    ha0 = json.loads((R / "horizon_aware/runs/horizon_aware_summary.json").read_text())
    s1 = json.loads((R / "step1_ablation/runs/step1_ablation_summary.json").read_text())
    s2a = json.loads((R / "step2a/runs/step2a_summary.json").read_text())
    s2b = json.loads((R / "step2b/runs/step2b_summary.json").read_text())
    s55 = json.loads((R / "sonnet55/runs/sonnet55_summary.json").read_text())["arms"]
    s55_t6 = json.loads((R / "s55_t6/runs/s55_t6_summary.json").read_text())["arms"]
    gpt62 = json.loads((R / "gpt62/runs/gpt62_summary.json").read_text())["arms"]
    exp3 = json.loads((R / "exp3_fresh100/runs/exp3_fresh100_clean_summary.json").read_text())["arms"]

    ids30 = sorted(p0["claude"]["per_task"].keys())
    ids70 = sorted(s2a["arms"]["cl_blind"]["per_task"].keys())
    ids100 = sorted(ids30 + ids70)
    ids50 = sorted(s2b["arms"]["haiku_blind"]["per_task"].keys())
    fresh100 = sorted(exp3["gpt62sol_fresh100_blind"]["per_task"].keys())

    rows = [
        ("Sonnet 4.6 n=100 HK", ids100, set(p0["claude"]["resolved_ids"]) | set(s2a["arms"]["cl_blind"]["hardkill"]["resolved_ids"]), set(ha0["claude_ha"]["resolved_ids"]) | set(s2a["arms"]["cl_ha"]["hardkill"]["resolved_ids"])),
        ("Sonnet 4.6 n=100 AS", ids100, set(s1["blind2"]["autosubmit_resolved_ids"]) | set(s2a["arms"]["cl_blind"]["autosubmit_resolved_ids"]), set(ha0["claude_ha"]["resolved_ids"]) | set(s2a["arms"]["cl_ha"]["autosubmit_resolved_ids"])),
        ("Sonnet 4.6 n=70 HK", ids70, s2a["arms"]["cl_blind"]["hardkill"]["resolved_ids"], s2a["arms"]["cl_ha"]["hardkill"]["resolved_ids"]),
        ("Sonnet 4.6 n=70 AS", ids70, s2a["arms"]["cl_blind"]["autosubmit_resolved_ids"], s2a["arms"]["cl_ha"]["autosubmit_resolved_ids"]),
        ("Haiku 4.5 n=50 HK", ids50, s2b["arms"]["haiku_blind"]["hardkill"]["resolved_ids"], s2b["arms"]["haiku_ha"]["hardkill"]["resolved_ids"]),
        ("Haiku 4.5 n=50 AS", ids50, s2b["arms"]["haiku_blind"]["autosubmit_resolved_ids"], s2b["arms"]["haiku_ha"]["autosubmit_resolved_ids"]),
        ("DS-chat n=100 HK", ids100, set(p0["deepseek"]["resolved_ids"]) | set(s2a["arms"]["ds_blind"]["hardkill"]["resolved_ids"]), set(ha0["deepseek_ha"]["resolved_ids"]) | set(s2a["arms"]["ds_ha"]["hardkill"]["resolved_ids"])),
        ("DS-chat n=70 AS", ids70, s2a["arms"]["ds_blind"]["autosubmit_resolved_ids"], s2a["arms"]["ds_ha"]["autosubmit_resolved_ids"]),
        ("DS-reasoner n=50 HK/AS", ids50, s2b["arms"]["r1_blind"]["hardkill"]["resolved_ids"], s2b["arms"]["r1_ha"]["hardkill"]["resolved_ids"]),
        ("Sonnet 5.5 T=50 n=30", ids30, s55["s55_blind"]["hardkill"]["resolved_ids"], s55["s55_ha"]["hardkill"]["resolved_ids"]),
        ("GPT-6.2-sol T=50 n=30", ids30, gpt62["gpt62sol_t50_blind"]["hardkill"]["resolved_ids"], gpt62["gpt62sol_t50_ha"]["hardkill"]["resolved_ids"]),
        ("GPT-6.2-astra T=50 n=30", ids30, gpt62["gpt62astra_t50_blind"]["hardkill"]["resolved_ids"], gpt62["gpt62astra_t50_ha"]["hardkill"]["resolved_ids"]),
        ("Sonnet 5.5 T=6 n=30 HK", ids30, s55_t6["s55_t6_blind"]["hardkill"]["resolved_ids"], s55_t6["s55_t6_ha"]["hardkill"]["resolved_ids"]),
        ("Sonnet 5.5 T=6 n=30 AS", ids30, s55_t6["s55_t6_blind"]["autosubmit_resolved_ids"], s55_t6["s55_t6_ha"]["autosubmit_resolved_ids"]),
        ("GPT-6.2-sol T=6 n=30 HK", ids30, gpt62["gpt62sol_t6_blind"]["hardkill"]["resolved_ids"], gpt62["gpt62sol_t6_ha"]["hardkill"]["resolved_ids"]),
        ("GPT-6.2-sol T=6 n=30 AS", ids30, gpt62["gpt62sol_t6_blind"]["autosubmit_resolved_ids"], gpt62["gpt62sol_t6_ha"]["autosubmit_resolved_ids"]),
        ("FRESH100 Sonnet 5.5 T=6 HK", fresh100, exp3["s55_fresh100_blind"]["hardkill"]["resolved_ids"], exp3["s55_fresh100_ha"]["hardkill"]["resolved_ids"]),
        ("FRESH100 Sonnet 5.5 T=6 AS", fresh100, exp3["s55_fresh100_blind"]["autosubmit_resolved_ids"], exp3["s55_fresh100_ha"]["autosubmit_resolved_ids"]),
        ("FRESH100 GPT-6.2-sol T=6 CLEAN HK", fresh100, exp3["gpt62sol_fresh100_blind"]["hardkill"]["resolved_ids"], exp3["gpt62sol_fresh100_ha"]["hardkill"]["resolved_ids"]),
        ("FRESH100 GPT-6.2-sol T=6 CLEAN AS", fresh100, exp3["gpt62sol_fresh100_blind"]["autosubmit_resolved_ids"], exp3["gpt62sol_fresh100_ha"]["autosubmit_resolved_ids"]),
    ]
    out = {}
    for name, ids, a, b in rows:
        r = paired_full(ids, a, b)
        out[name] = r
        print(f"{name:34s}: {r['n1']:2d}/{r['n']} -> {r['n2']:2d}/{r['n']} ({r['diff_pp']:+5.1f}pp, {r['g']}/{r['l']}, 95% score CI [{r['ci95'][0]:+5.1f}, {r['ci95'][1]:+5.1f}], p={r['p']:.4g})")

    gb = exp3["gpt62sol_fresh100_blind"]["per_task"]
    gh = exp3["gpt62sol_fresh100_ha"]["per_task"]
    print("\nCLEAN 100/100 GPT-6.2-sol non-empty diffs: Blind=", sum(1 for r in gb.values() if r["has_patch"] or r["has_salvaged"]), "HA=", sum(1 for r in gh.values() if r["has_patch"] or r["has_salvaged"]))
    print("CLEAN 100/100 GPT-6.2-sol exit_status: Blind=", dict(Counter(r["exit_status"] for r in gb.values())), "HA=", dict(Counter(r["exit_status"] for r in gh.values())))

    (R / "reproduced_all_v5.json").write_text(json.dumps(out, indent=2))

    csv_path = R / "per_task_exp3_audit.csv"
    with open(csv_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["task_id", "model", "arm", "exit_status", "steps", "cost_usd", "diff_source", "has_submitted_patch", "has_salvaged_patch", "resolved_hk", "resolved_autosub"])
        for arm_key, model_lbl in [
            ("gpt62sol_fresh100_blind", "openai/gpt-6.2-sol"),
            ("gpt62sol_fresh100_ha", "openai/gpt-6.2-sol"),
            ("s55_fresh100_blind", "anthropic/claude-sonnet-5-5"),
            ("s55_fresh100_ha", "anthropic/claude-sonnet-5-5"),
        ]:
            arm = exp3[arm_key]
            hk_set = set(arm["hardkill"]["resolved_ids"])
            as_set = set(arm["autosubmit_resolved_ids"])
            for iid in fresh100:
                r = arm["per_task"][iid]
                dsrc = "submitted_patch" if r["has_patch"] else ("salvaged_git_diff" if r["has_salvaged"] else "empty"); w.writerow([iid, model_lbl, arm_key, r["exit_status"], r["steps"], r["cost_usd"], dsrc, r["has_patch"], r["has_salvaged"], iid in hk_set, iid in as_set])

    # Exact 37/37 empty-diff attribution & 10,000-resample paired bootstrap for Diff-in-Diff (+34.0 pp)
    import random
    cb, ch = exp3['s55_fresh100_blind'], exp3['s55_fresh100_ha']
    gb_as, gh_as = set(exp3['gpt62sol_fresh100_blind']['autosubmit_resolved_ids']), set(exp3['gpt62sol_fresh100_ha']['autosubmit_resolved_ids'])
    cb_as, ch_as = set(cb['autosubmit_resolved_ids']), set(ch['autosubmit_resolved_ids'])
    gained_gpt = sorted(gh_as - gb_as)
    empty_in_blind = [t for t in gained_gpt if (not gb[t]['has_patch']) and (not gb[t]['has_salvaged'])]
    dd = [(int(t in gh_as) - int(t in gb_as)) - (int(t in ch_as) - int(t in cb_as)) for t in fresh100]
    rng = random.Random(20261203)
    boots = sorted(sum(dd[rng.randrange(len(dd))] for _ in range(len(dd))) / len(dd) * 100.0 for _ in range(10000))
    print(f'EXACT ATTRIBUTION: {len(empty_in_blind)}/{len(gained_gpt)} GPT gained tasks had EMPTY measured git diff in Blind')
    print(f'DIFF-IN-DIFF (GPT - Claude): {sum(dd)/len(dd)*100:+.1f}pp | 95% paired bootstrap CI [{boots[250]:+.1f}, {boots[9750]:+.1f}]pp')
    print("WROTE", csv_path, "and results/reproduced_all_v5.json")


if __name__ == "__main__":
    main()
